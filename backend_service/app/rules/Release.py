from sqlalchemy.orm import Session

from ..models.Release import Release as model_release
from ..models.IdempotencyKey import IdempotencyKey as model_idempotency
from ..models.AuditLog import AuditLog as model_audit
from ..enum.EnvEnum import EnvEnum as model_envEnum
from ..enum.StatusEnum import StatusEnum as model_statusEnum
from ..schemas.Release import ReleaseCreate as schema_release_create
from sqlalchemy import update, select, func
from typing import Optional
from datetime import datetime
from .Approval import count_approvals as rule_count_approvals
from .Score import compute_score as rule_compute_score
from .Policy import POLICY as rule_policy


def create_release(db: Session, release_in: schema_release_create):
    rel = model_release.Release(
        application_id=release_in.application_id,
        version=release_in.version,
        env=release_in.env,
        evidence_url=release_in.evidence_url,
    )
    db.add(rel)
    db.commit()
    db.refresh(rel)
    return rel


def get_release(db: Session, release_id: int):
    return db.query(model_release).filter(model_release.id == release_id).first()

def promote_release(db: Session, release_id: int, target_env: str, idempotency_key: Optional[str], actor: Optional[str] = None):
    # Idempotency check
    if idempotency_key:
        existing = db.query(model_idempotency).filter(model_idempotency.key == idempotency_key).first()
        if existing:
            return get_release(db, existing.resource_id or release_id)

    rel = get_release(db, release_id)
    if not rel:
        return None

    # Promotion rules
    if rel.env == model_envEnum.DEV and target_env == model_envEnum.PRE_PROD.value:
        allowed = True
    elif rel.env == model_envEnum.PRE_PROD and target_env == model_envEnum.PROD.value:
        approvals = rule_count_approvals(db, release_id)
        score = rule_compute_score(rel.evidence_url, rel)
        allowed = approvals >= rule_policy.POLICY['minApprovals'] and score >= rule_policy.POLICY['minScore']
        if not allowed:
            return False
    else:
        allowed = False

    if not allowed:
        return False

    # Optimistic locking update: ensure version_row matches
    current_version = rel.version_row
    stmt = (
        update(model_release)
        .where(model_release.id == release_id)
        .where(model_release.version_row == current_version)
        .values(env=target_env, status=model_statusEnum.DEPLOYED, deployed_at=datetime.utcnow(), version_row=current_version + 1)
    )
    res = db.execute(stmt)
    if res.rowcount == 0:
        db.rollback()
        raise Exception('OptimisticLockError')
    db.commit()

    # create idempotency record
    if idempotency_key:
        ik = model_idempotency(key=idempotency_key, action='promote', resource_id=release_id)
        db.add(ik)
        db.commit()

    # audit
    audit = model_audit(actor=actor or 'system', action='promote', entity='release', entity_id=release_id, payload={'target_env': target_env})
    db.add(audit)
    db.commit()

    return get_release(db, release_id)
