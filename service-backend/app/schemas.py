from pydantic import BaseModel, HttpUrl, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class EnvEnum(str, Enum):
    DEV = "DEV"
    PRE_PROD = "PRE-PROD"
    PROD = "PROD"


class StatusEnum(str, Enum):
    PENDING = "PENDING"
    DEPLOYED = "DEPLOYED"
    FAILED = "FAILED"


class ApplicationCreate(BaseModel):
    name: str
    owner_team: Optional[str] = None
    repo_url: Optional[str] = None


class ApplicationOut(BaseModel):
    id: int
    name: str
    owner_team: Optional[str]
    repo_url: Optional[str]
    created_at: datetime

    class Config:
        orm_mode = True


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


class PromoteRequest(BaseModel):
    target_env: EnvEnum


class AuditFilter(BaseModel):
    actor: Optional[str]
    action: Optional[str]
    entity: Optional[str]
