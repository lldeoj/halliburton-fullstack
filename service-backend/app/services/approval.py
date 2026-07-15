from sqlalchemy.orm import Session
from app.models import Approval, EnvEnum, StatusEnum, Release
from app import schemas


def count_approvals(db: Session, release_id: int):
    return db.query(Approval).filter(Approval.release_id == release_id, Approval.outcome == 'APPROVE').count()


def add_approval(db: Session, approval: schemas.ApprovalCreate):
    a = Approval(release_id=approval.release_id, approver_email=approval.approver_email, outcome=approval.outcome, notes=approval.notes)
    db.add(a)
    db.commit()
    db.refresh(a)

    rel = db.query(Release).filter(Release.id == approval.release_id).first()
    if rel and rel.env == EnvEnum.PROD:
        if approval.outcome == 'APPROVE':
            rel.status = StatusEnum.DEPLOYED
        elif approval.outcome == 'REJECT':
            rel.status = StatusEnum.FAILED
        db.commit()

    return a


def get_approvals(db: Session):
    return db.query(Approval).order_by(Approval.timestamp.desc()).all()
