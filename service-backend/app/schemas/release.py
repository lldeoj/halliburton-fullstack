from typing import Optional
from datetime import datetime
from pydantic import BaseModel
from .enums import EnvEnum, StatusEnum


class ReleaseCreate(BaseModel):
    application_id: int
    version: str
    env: EnvEnum
    evidence_url: Optional[str] = None


class ReleaseOut(BaseModel):
    id: int
    application_id: int
    version: str
    env: EnvEnum
    status: StatusEnum
    evidence_url: Optional[str]
    version_row: int
    created_at: datetime
    deployed_at: Optional[datetime]

    class Config:
        orm_mode = True
