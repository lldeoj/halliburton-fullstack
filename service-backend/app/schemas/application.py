from typing import Optional
from datetime import datetime
from pydantic import BaseModel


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
