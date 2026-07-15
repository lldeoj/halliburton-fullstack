from typing import Optional
from datetime import datetime
from pydantic import BaseModel


class ApprovalCreate(BaseModel):
    release_id: int
    approver_email: str
    outcome: str
    notes: Optional[str] = None


class ApprovalOut(BaseModel):
    id: int
    release_id: int
    approver_email: str
    outcome: str
    notes: Optional[str]
    timestamp: datetime

    class Config:
        orm_mode = True
