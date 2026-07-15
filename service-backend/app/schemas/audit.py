from typing import Optional
from pydantic import BaseModel


class AuditFilter(BaseModel):
    actor: Optional[str]
    action: Optional[str]
    entity: Optional[str]
