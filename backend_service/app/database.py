from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os

_engine = None
_SessionLocal = None
Base = declarative_base()


def get_engine():
    global _engine, _SessionLocal
    url = os.getenv("DATABASE_URL", "sqlite:///./test.db")
    if _engine is None or str(_engine.url) != url:
        connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
        _engine = create_engine(url, connect_args=connect_args)
        _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine)
    return _engine


def get_sessionmaker():
    global _SessionLocal
    if _SessionLocal is None:
        get_engine()
    return _SessionLocal


def init_db():
    engine = get_engine()
    Base.metadata.create_all(bind=engine)


# Backwards-compatible module-level engine reference
engine = get_engine()
