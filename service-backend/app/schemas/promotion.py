from pydantic import BaseModel
from .enums import EnvEnum


class PromoteRequest(BaseModel):
    target_env: EnvEnum
