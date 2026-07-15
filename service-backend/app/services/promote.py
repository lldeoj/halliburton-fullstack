from datetime import datetime
from typing import Optional, Tuple
from sqlalchemy import update
from sqlalchemy.orm import Session
from app.exceptions import AlreadyDeployed, PromotionRuleViolation, OptimisticLockError
from app.models import AuditLog, EnvEnum, IdempotencyKey, Release, StatusEnum
from app.businessRules.promotion_rules import PromotionRules
from .approval import count_approvals
from .policy import load_policy
from .score import compute_score


def promote_release(db: Session, release_id: int, target_env: str, idempotency_key: Optional[str], actor: Optional[str] = None) -> Tuple[Optional[Release], Optional[str]]:
    """
    Promote a release to a target environment with business rule validation.
    """
    if idempotency_key:
        existing = db.query(IdempotencyKey).filter(IdempotencyKey.key == idempotency_key).first()
        if existing:
            return db.query(Release).filter(Release.id == (existing.resource_id or release_id)).first(), None

    rel = db.query(Release).filter(Release.id == release_id).first()
    if not rel:
        raise PromotionRuleViolation("Release not found")

    if rel.status == StatusEnum.DEPLOYED:
        raise AlreadyDeployed()

    policy = load_policy()

    if rel.env == EnvEnum.DEV and target_env == EnvEnum.PRE_PROD.value:
        allowed, error_msg = PromotionRules.can_promote_from_dev()
    elif rel.env == EnvEnum.PRE_PROD and target_env == EnvEnum.PROD.value:
        approvals = count_approvals(db, release_id)
        score = compute_score(rel.evidence_url, rel)
        allowed, error_msg = PromotionRules.can_promote_from_pre_prod(approvals, score, policy)
    else:
        allowed, error_msg = False, f"Invalid promotion: {rel.env} -> {target_env}"

    if not allowed:
        raise PromotionRuleViolation(error_msg)

    current_version = rel.version_row
    stmt = (
        update(Release)
        .where(Release.id == release_id)
        .where(Release.version_row == current_version)
        .values(status=StatusEnum.DEPLOYED, deployed_at=datetime.utcnow(), version_row=current_version + 1)
    )
    res = db.execute(stmt)
    if res.rowcount == 0:
        db.rollback()
        raise OptimisticLockError()
    db.commit()

    if idempotency_key:
        ik = IdempotencyKey(key=idempotency_key, action='promote', resource_id=release_id)
        db.add(ik)
        db.commit()

    audit = AuditLog(actor=actor or 'system', action='promote', entity='release', entity_id=release_id, payload={'target_env': target_env})
    db.add(audit)
    db.commit()

    return db.query(Release).filter(Release.id == release_id).first(), None
