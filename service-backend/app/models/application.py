from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from app.database import Base


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    owner_team = Column(String, nullable=True)
    repo_url = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
