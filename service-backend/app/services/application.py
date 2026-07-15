from sqlalchemy.orm import Session
from app.models import Application
from app import schemas


def create_application(db: Session, app_in: schemas.ApplicationCreate):
    app = Application(name=app_in.name, owner_team=app_in.owner_team, repo_url=app_in.repo_url)
    db.add(app)
    db.commit()
    db.refresh(app)
    return app


def get_applications(db: Session):
    return db.query(Application).order_by(Application.created_at.desc()).all()
