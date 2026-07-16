from typing import Optional
from pydantic import BaseModel


class AuditFilter(BaseModel):
    actor: Optional[str] = None
    action: Optional[str] = None
    entity: Optional[str] = None
