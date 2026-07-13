from sqlalchemy.orm import Session

from ..models import Application as model_application
from ..enum.EnvEnum import EnvEnum

def create_application(db: Session, app_in: EnvEnum.ApplicationCreate):
    app = model_application.Application(name=app_in.name, owner_team=app_in.owner_team, repo_url=app_in.repo_url)
    db.add(app)
    db.commit()
    db.refresh(app)
    return app
