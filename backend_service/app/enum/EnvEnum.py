from pydantic import BaseModel, HttpUrl, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class EnvEnum(str, Enum):
    DEV = "DEV"
    PRE_PROD = "PRE-PROD"
    PROD = "PROD"