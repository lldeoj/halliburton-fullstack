from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, Enum, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database.database import Base
from ..enum.EnvEnum import EnvEnum
from ..enum.StatusEnum import StatusEnum


class Release(Base):
    __tablename__ = "releases"
    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=False)
    version = Column(String, nullable=False)
    env = Column(Enum(EnvEnum), nullable=False)
    status = Column(Enum(StatusEnum), default=StatusEnum.PENDING, nullable=False)
    evidence_url = Column(String, nullable=True)
    version_row = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    deployed_at = Column(DateTime(timezone=True), nullable=True)

    __table_args__ = (UniqueConstraint('application_id', 'version', 'env', name='uq_release_app_version_env'),)

    application = relationship("Application")

