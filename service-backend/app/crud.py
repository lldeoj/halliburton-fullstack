from sqlalchemy.orm import Session
from . import models, schemas
from sqlalchemy import update, select, func
from typing import Optional
from datetime import datetime


POLICY = {
    "minApprovals": 1,
    "minScore": 60,
    "freezeWindows": [],
}


def create_application(db: Session, app_in: schemas.ApplicationCreate):
    app = models.Application(name=app_in.name, owner_team=app_in.owner_team, repo_url=app_in.repo_url)
    db.add(app)
    db.commit()
    db.refresh(app)
    return app


def create_release(db: Session, r_in: schemas.ReleaseCreate):
    rel = models.Release(application_id=r_in.application_id, version=r_in.version, env=r_in.env, evidence_url=r_in.evidence_url)
    db.add(rel)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(rel)
    return rel


def get_release(db: Session, release_id: int):
    return db.query(models.Release).filter(models.Release.id == release_id).first()


def get_applications(db: Session):
    return db.query(models.Application).order_by(models.Application.created_at.desc()).all()


def get_releases(db: Session):
    return db.query(models.Release).order_by(models.Release.created_at.desc()).all()


def count_approvals(db: Session, release_id: int):
    return db.query(models.Approval).filter(models.Approval.release_id == release_id, models.Approval.outcome == 'APPROVE').count()


def add_approval(db: Session, approval: schemas.ApprovalCreate):
    a = models.Approval(release_id=approval.release_id, approver_email=approval.approver_email, outcome=approval.outcome, notes=approval.notes)
    db.add(a)
    db.commit()
    db.refresh(a)
    return a


def compute_score(evidence_url: Optional[str], release: models.Release) -> int:
    # Simple deterministic scoring rules documented in README
    if not evidence_url:
        return 0
    url = evidence_url.lower()
    score = 0
    if url.startswith('http'):
        score += 30
    if 'report' in url:
        score += 20
    if 'pass' in url or 'passed' in url:
        score += 50
    return min(100, score)


def promote_release(db: Session, release_id: int, target_env: str, idempotency_key: Optional[str], actor: Optional[str] = None):
    # Idempotency check
    if idempotency_key:
        existing = db.query(models.IdempotencyKey).filter(models.IdempotencyKey.key == idempotency_key).first()
        if existing:
            return get_release(db, existing.resource_id or release_id)

    rel = get_release(db, release_id)
    if not rel:
        return None

    # Promotion rules
    if rel.env == models.EnvEnum.DEV and target_env == models.EnvEnum.PRE_PROD.value:
        allowed = True
    elif rel.env == models.EnvEnum.PRE_PROD and target_env == models.EnvEnum.PROD.value:
        approvals = count_approvals(db, release_id)
        score = compute_score(rel.evidence_url, rel)
        allowed = approvals >= POLICY['minApprovals'] and score >= POLICY['minScore']
        if not allowed:
            return False
    else:
        allowed = False

    if not allowed:
        return False

    # Optimistic locking update: ensure version_row matches
    current_version = rel.version_row
    stmt = (
        update(models.Release)
        .where(models.Release.id == release_id)
        .where(models.Release.version_row == current_version)
        .values(env=target_env, status=models.StatusEnum.DEPLOYED, deployed_at=datetime.utcnow(), version_row=current_version + 1)
    )
    res = db.execute(stmt)
    if res.rowcount == 0:
        db.rollback()
        raise Exception('OptimisticLockError')
    db.commit()

    # create idempotency record
    if idempotency_key:
        ik = models.IdempotencyKey(key=idempotency_key, action='promote', resource_id=release_id)
        db.add(ik)
        db.commit()

    # audit
    audit = models.AuditLog(actor=actor or 'system', action='promote', entity='release', entity_id=release_id, payload={'target_env': target_env})
    db.add(audit)
    db.commit()

    return get_release(db, release_id)


def create_audit(db: Session, actor: str, action: str, entity: str, entity_id: Optional[int], payload: Optional[dict]):
    a = models.AuditLog(actor=actor, action=action, entity=entity, entity_id=entity_id, payload=payload)
    db.add(a)
    db.commit()
    db.refresh(a)
    return a
