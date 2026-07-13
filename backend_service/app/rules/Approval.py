from sqlalchemy.orm import Session
from ..models import Approval as model_approval
from ..enum.EnvEnum import EnvEnum

def count_approvals(db: Session, release_id: int):
    return db.query(model_approval.Approval).filter(model_approval.Approval.release_id == release_id, model_approval.Approval.outcome == 'APPROVE').count()


def add_approval(db: Session, approval: EnvEnum.ApprovalCreate):
    a = model_approval.Approval(release_id=approval.release_id, approver_email=approval.approver_email, outcome=approval.outcome, notes=approval.notes)
    db.add(a)
    db.commit()
    db.refresh(a)
    return a
