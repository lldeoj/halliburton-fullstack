from enum import Enum


class EnvEnum(str, Enum):
    DEV = "DEV"
    PRE_PROD = "PRE-PROD"
    PROD = "PROD"


class StatusEnum(str, Enum):
    PENDING = "PENDING"
    DEPLOYED = "DEPLOYED"
    FAILED = "FAILED"
