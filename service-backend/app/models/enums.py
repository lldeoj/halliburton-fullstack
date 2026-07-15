import enum


class EnvEnum(str, enum.Enum):
    DEV = "DEV"
    PRE_PROD = "PRE-PROD"
    PROD = "PROD"


class StatusEnum(str, enum.Enum):
    PENDING = "PENDING"
    DEPLOYED = "DEPLOYED"
    FAILED = "FAILED"
