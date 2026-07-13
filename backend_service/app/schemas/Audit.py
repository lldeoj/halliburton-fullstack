from pydantic import BaseModel, HttpUrl, Field
from typing import Optional
from datetime import datetime
from enum import Enum

class AuditFilter(BaseModel):
    actor: Optional[str]
    action: Optional[str]
    entity: Optional[str]
