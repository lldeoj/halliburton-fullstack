from fastapi import FastAPI, Depends, HTTPException, Header, Request
from fastapi.responses import JSONResponse, PlainTextResponse
from app import database, schemas
from app import services as crud
from app.models import AuditLog
from app.exceptions import ApplicationException, UniqueConstraintViolation, OptimisticLockError
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.database import get_sessionmaker
import json
import time
from pathlib import Path
import os
import jwt
from jwt import PyJWTError

JWT_SECRET = os.getenv('JWT_SECRET', 'please-change-this-secret-to-a-long-random-value-please-2026-07-16')

app = FastAPI(title="Release Manager API")
POLICY_PATH = Path(__file__).resolve().parent / 'policy.json'
request_count = 0
route_metrics = {}

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    global request_count
    request_count += 1
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start) * 1000
    route = request.url.path or 'unknown'
    entry = route_metrics.setdefault(route, {'count': 0, 'total_ms': 0.0})
    entry['count'] += 1
    entry['total_ms'] += duration_ms
    return response

@app.get('/metrics')
def metrics():
    lines = [
        '# HELP backend_http_requests_total Total HTTP requests',
        '# TYPE backend_http_requests_total counter',
        f'backend_http_requests_total {request_count}',
        '# HELP backend_route_requests_total Requests by route',
        '# TYPE backend_route_requests_total counter',
    ]
    for route, entry in route_metrics.items():
        lines.append(f'backend_route_requests_total{{route="{route}"}} {entry["count"]}')
    lines.append('# HELP backend_route_duration_ms_total Total response time by route')
    lines.append('# TYPE backend_route_duration_ms_total counter')
    for route, entry in route_metrics.items():
        lines.append(f'backend_route_duration_ms_total{{route="{route}"}} {entry["total_ms"]}')
    return PlainTextResponse('\n'.join(lines) + '\n')


def load_policy_on_startup():
    if POLICY_PATH.exists():
        with POLICY_PATH.open('r', encoding='utf-8') as handle:
            return json.load(handle)
    return {}


def decode_token(x_token: str | None):
    if not x_token:
        raise HTTPException(status_code=401, detail={
            'code': 'AUTH_REQUIRED',
            'message': 'X-TOKEN header required',
            'details': None,
        })
    try:
        payload = jwt.decode(x_token, JWT_SECRET, algorithms=['HS512'])
        return payload
    except PyJWTError as exc:
        raise HTTPException(status_code=401, detail={
            'code': 'INVALID_TOKEN',
            'message': 'Invalid or expired token',
            'details': str(exc),
        })


def validate_role_match(payload: dict, x_user_role: str | None):
    if not x_user_role:
        return
    token_role = str(payload.get('role', '')).lower()
    if token_role != x_user_role.lower():
        raise HTTPException(status_code=403, detail={
            'code': 'ROLE_MISMATCH',
            'message': 'x-user-role does not match role encoded in token',
            'details': None,
        })


def get_db():
    SessionLocal = get_sessionmaker()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.exception_handler(ApplicationException)
async def application_exception_handler(request: Request, exc: ApplicationException):
    return JSONResponse(
        status_code=exc.http_status,
        content=exc.to_dict(),
    )


@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):
    """Handle database constraint violations"""
    error_str = str(exc).lower()
    
    # UniqueViolation
    if 'unique' in error_str or 'duplicate key' in error_str or 'duplicate' in error_str:
        # Extract constraint name if possible
        if 'uq_' in error_str:
            import re
            match = re.search(r'uq_(\w+)', error_str)
            table = match.group(1) if match else 'unknown'
        else:
            table = 'unknown'
        
        app_exc = UniqueConstraintViolation(table=table, keys="application_id, version, env")
        return JSONResponse(
            status_code=app_exc.http_status,
            content=app_exc.to_dict(),
        )
    
    # Generic integrity error
    return JSONResponse(
        status_code=409,
        content={
            "code": "DATABASE_CONSTRAINT_ERROR",
            "message": "Database constraint violation",
            "details": "The operation violates a database constraint",
        },
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """Handle generic exceptions including SQLite errors"""
    error_str = str(exc).lower()
    
    # Check for SQLite constraint errors
    if 'unique constraint failed' in error_str:
        app_exc = UniqueConstraintViolation(table='release', keys='application_id, version, env')
        return JSONResponse(
            status_code=app_exc.http_status,
            content=app_exc.to_dict(),
        )
    
    if 'foreign key constraint failed' in error_str:
        return JSONResponse(
            status_code=400,
            content={
                "code": "FOREIGN_KEY_VIOLATION",
                "message": "Cannot perform this operation due to related records",
                "details": "The referenced record does not exist",
            },
        )
    
    # If it's an ApplicationException, handle it
    if isinstance(exc, ApplicationException):
        return JSONResponse(
            status_code=exc.http_status,
            content=exc.to_dict(),
        )
    
    # Generic error
    return JSONResponse(
        status_code=500,
        content={
            "code": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected error occurred",
            "details": str(exc) if str(exc) else "Unknown error",
        },
    )


@app.on_event("startup")
def on_startup():
    database.init_db()
    policy = load_policy_on_startup()
    if policy:
        crud.POLICY.update(policy)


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
        error_str = str(e).lower()
        # Check for unique constraint violation
        if 'unique' in error_str or 'duplicate' in error_str or 'uq_' in error_str:
            app_exc = UniqueConstraintViolation(table='release', keys='application_id, version, env')
            raise HTTPException(status_code=app_exc.http_status, detail=app_exc.to_dict())
        # Generic error
        raise HTTPException(status_code=400, detail={"code": "CREATE_ERROR", "message": str(e)})


@app.get("/api/applications", response_model=list[schemas.ApplicationOut])
def list_applications(db: Session = Depends(get_db)):
    return crud.get_applications(db)


@app.get("/api/releases", response_model=list[schemas.ReleaseOut])
def list_releases(db: Session = Depends(get_db)):
    return crud.get_releases(db)


@app.get("/api/approvals", response_model=list[schemas.ApprovalOut])
def list_approvals(db: Session = Depends(get_db)):
    return crud.get_approvals(db)


@app.post("/api/releases/{release_id}/approve")
def approve_release(
    release_id: int,
    approval: schemas.ApprovalCreate,
    x_user_role: str | None = Header(default=None),
    x_token: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    payload = decode_token(x_token)
    validate_role_match(payload, x_user_role)
    a = crud.add_approval(db, approval)
    crud.create_audit(db, actor=approval.approver_email, action='approve', entity='release', entity_id=release_id, payload={'outcome': approval.outcome})
    return {"ok": True}


@app.post("/api/releases/{release_id}/promote", response_model=schemas.ReleaseOut)
def promote(release_id: int, payload: schemas.PromoteRequest, request: Request, idempotency_key: str | None = Header(default=None), db: Session = Depends(get_db)):
    result, _ = crud.promote_release(db, release_id, payload.target_env.value, idempotency_key, actor='api')
    return result


@app.get("/api/releases/{release_id}/score")
def score(release_id: int, db: Session = Depends(get_db)):
    rel = crud.get_release(db, release_id)
    if not rel:
        raise HTTPException(status_code=404, detail="Release not found")
    sc = crud.compute_score(rel.evidence_url, rel)
    return {"score": sc}


@app.get("/api/audit")
def get_audit(
    actor: str | None = None,
    action: str | None = None,
    entity: str | None = None,
    limit: int = 100,
    x_user_role: str | None = Header(default=None),
    x_token: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    q = db.query(AuditLog)
    payload = decode_token(x_token)
    validate_role_match(payload, x_user_role)
    if actor:
        q = q.filter(AuditLog.actor == actor)
    if action:
        q = q.filter(AuditLog.action == action)
    if entity:
        q = q.filter(AuditLog.entity == entity)

    limit = max(1, min(limit, 500))
    return q.order_by(AuditLog.timestamp.desc()).limit(limit).all()


if __name__ == '__main__':
    import uvicorn
    uvicorn.run('main:app', host='0.0.0.0', port=8000, reload=True)
