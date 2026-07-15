from sqlalchemy.orm import Session
from app.models import Release
from app import schemas


def create_release(db: Session, r_in: schemas.ReleaseCreate):
    rel = Release(application_id=r_in.application_id, version=r_in.version, env=r_in.env, evidence_url=r_in.evidence_url)
    db.add(rel)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(rel)
    return rel


def get_release(db: Session, release_id: int):
    return db.query(Release).filter(Release.id == release_id).first()


def get_releases(db: Session):
    return db.query(Release).order_by(Release.created_at.desc()).all()
