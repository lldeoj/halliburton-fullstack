from sqlalchemy.orm import Session

from ..models.AuditLog import AuditLog as model_audit
from typing import Optional


def create_audit(db: Session, actor: str, action: str, entity: str, entity_id: Optional[int], payload: Optional[dict]):
    a = model_audit.AuditLog(actor=actor, action=action, entity=entity, entity_id=entity_id, payload=payload)
    db.add(a)
    db.commit()
    db.refresh(a)
    return a
