from pydantic import BaseModel, HttpUrl, Field
from typing import Optional
from datetime import datetime
from enum import Enum

class ApprovalCreate(BaseModel):
    release_id: int
    approver_email: str
    outcome: str
    notes: Optional[str] = None