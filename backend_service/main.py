from fastapi import FastAPI, Depends, HTTPException, Header, Request
from sqlalchemy.orm import Session
from app.database import database
from app.database.database import get_sessionmaker
from app.rules.Application import create_application as rule_create_application
from app.rules.Approval import add_approval as rule_add_approval
from app.rules.Audit import create_audit as rule_create_audit
from app.rules.Release import create_release as rule_create_release, get_release as rule_get_release, promote_release as rule_promote_release
from app.rules.Score import compute_score as rule_compute_score
from app.models.AuditLog import AuditLog as audit
from app.schemas import ApplicationCreate, ApplicationOut, ApprovalCreate, ReleaseCreate, ReleaseOut
from app.enum.EnvEnum import EnvEnum

app = FastAPI(title="Manager API")


def get_db():
    SessionLocal = get_sessionmaker()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.on_event("startup")
def on_startup():
    database.init_db()


@app.post("/api/applications", response_model=ApplicationOut)
def create_application(a: ApplicationCreate, db: Session = Depends(get_db)):
    try:
        app_obj = rule_create_application(db, a)
        rule_create_audit(db, actor='system', action='createApplication', entity='application', entity_id=app_obj.id, payload={'name': app_obj.name})
        return app_obj
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/releases", response_model=ReleaseOut)
def create_release(r: ReleaseCreate, db: Session = Depends(get_db)):
    try:
        rel = rule_create_release(db, r)
        rule_create_audit(db, actor='system', action='createRelease', entity='release', entity_id=rel.id, payload={'version': rel.version, 'env': rel.env})
        return rel
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/releases/{release_id}/approve")
def approve_release(release_id: int, approval: ApprovalCreate, db: Session = Depends(get_db)):
    a = rule_add_approval(db, approval)
    rule_create_audit(db, actor=approval.approver_email, action='approve', entity='release', entity_id=release_id, payload={'outcome': approval.outcome})
    return {"ok": True}


@app.post("/api/releases/{release_id}/promote", response_model=ReleaseOut)
def promote(release_id: int, target_env: EnvEnum, request: Request, idempotency_key: str | None = Header(default=None), db: Session = Depends(get_db)):
    try:
        result = rule_promote_release(db, release_id, target_env.value, idempotency_key, actor='api')
        if result is None:
            raise HTTPException(status_code=404, detail="Release not found")
        if result is False:
            raise HTTPException(status_code=400, detail="Promotion rules not satisfied")
        return result
    except Exception as e:
        if 'OptimisticLockError' in str(e):
            raise HTTPException(status_code=409, detail='Version conflict')
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/releases/{release_id}/score")
def score(release_id: int, db: Session = Depends(get_db)):
    rel = rule_get_release(db, release_id)
    if not rel:
        raise HTTPException(status_code=404, detail="Release not found")
    sc = rule_compute_score(rel.evidence_url, rel)
    return {"score": sc}


@app.get("/api/audit")
def get_audit(actor: str | None = None, action: str | None = None, entity: str | None = None, db: Session = Depends(get_db)):
    q = db.query(audit.AuditLog)
    if actor:
        q = q.filter(audit.AuditLog.actor == actor)
    if action:
        q = q.filter(audit.AuditLog.action == action)
    if entity:
        q = q.filter(audit.AuditLog.entity == entity)
    return q.order_by(audit.AuditLog.timestamp.desc()).limit(100).all()


if __name__ == '__main__':
    import uvicorn
    uvicorn.run('main:app', host='0.0.0.0', port=8000, reload=True)
