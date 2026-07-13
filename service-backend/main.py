from fastapi import FastAPI, Depends, HTTPException, Header, Request
from app import database, models, schemas, crud
from sqlalchemy.orm import Session
from app.database import get_sessionmaker

app = FastAPI(title="Release Manager API")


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


@app.post("/api/applications", response_model=schemas.ApplicationOut)
def create_application(a: schemas.ApplicationCreate, db: Session = Depends(get_db)):
    try:
        app_obj = crud.create_application(db, a)
        crud.create_audit(db, actor='system', action='createApplication', entity='application', entity_id=app_obj.id, payload={'name': app_obj.name})
        return app_obj
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/releases", response_model=schemas.ReleaseOut)
def create_release(r: schemas.ReleaseCreate, db: Session = Depends(get_db)):
    try:
        rel = crud.create_release(db, r)
        crud.create_audit(db, actor='system', action='createRelease', entity='release', entity_id=rel.id, payload={'version': rel.version, 'env': rel.env})
        return rel
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/applications", response_model=list[schemas.ApplicationOut])
def list_applications(db: Session = Depends(get_db)):
    return crud.get_applications(db)


@app.get("/api/releases", response_model=list[schemas.ReleaseOut])
def list_releases(db: Session = Depends(get_db)):
    return crud.get_releases(db)


@app.post("/api/releases/{release_id}/approve")
def approve_release(release_id: int, approval: schemas.ApprovalCreate, db: Session = Depends(get_db)):
    a = crud.add_approval(db, approval)
    crud.create_audit(db, actor=approval.approver_email, action='approve', entity='release', entity_id=release_id, payload={'outcome': approval.outcome})
    return {"ok": True}


@app.post("/api/releases/{release_id}/promote", response_model=schemas.ReleaseOut)
def promote(release_id: int, payload: schemas.PromoteRequest, request: Request, idempotency_key: str | None = Header(default=None), db: Session = Depends(get_db)):
    try:
        result = crud.promote_release(db, release_id, payload.target_env.value, idempotency_key, actor='api')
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
    rel = crud.get_release(db, release_id)
    if not rel:
        raise HTTPException(status_code=404, detail="Release not found")
    sc = crud.compute_score(rel.evidence_url, rel)
    return {"score": sc}


@app.get("/api/audit")
def get_audit(actor: str | None = None, action: str | None = None, entity: str | None = None, db: Session = Depends(get_db)):
    q = db.query(models.AuditLog)
    if actor:
        q = q.filter(models.AuditLog.actor == actor)
    if action:
        q = q.filter(models.AuditLog.action == action)
    if entity:
        q = q.filter(models.AuditLog.entity == entity)
    return q.order_by(models.AuditLog.timestamp.desc()).limit(100).all()


if __name__ == '__main__':
    import uvicorn
    uvicorn.run('main:app', host='0.0.0.0', port=8000, reload=True)
