from typing import Optional
from sqlalchemy.orm import Session
from app.models import AuditLog


def create_audit(db: Session, actor: str, action: str, entity: str, entity_id: Optional[int], payload: Optional[dict]):
    a = AuditLog(actor=actor, action=action, entity=entity, entity_id=entity_id, payload=payload)
    db.add(a)
    db.commit()
    db.refresh(a)
    return a
