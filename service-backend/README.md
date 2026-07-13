Release Manager FastAPI

Quickstart

- Install: `pip install -r requirements.txt`
- Run locally (SQLite default): `uvicorn main:app --reload --host 0.0.0.0 --port 8000`
- Set `DATABASE_URL` to a Postgres connection for production.

Endpoints
- `POST /api/applications` create application
- `POST /api/releases` create release
- `POST /api/releases/{id}/promote` promote release (Idempotency-Key optional header)
- `GET /api/releases/{id}/score` compute evidence score
- `GET /api/audit` query audit logs

Evidence scoring rules
- +30 if URL starts with http
- +20 if URL contains 'report'
- +50 if URL contains 'pass' or 'passed'

Concurrency & idempotency
- `Release.version_row` is used for optimistic locking; concurrent updates return 409.
- Optional `Idempotency-Key` header is stored in `idempotency_keys` to deduplicate promote requests.

Running with Docker Compose (Postgres)

1. From this folder run:

```bash
docker-compose up --build
```

2. The backend will wait for Postgres to be ready. API will be available at `http://localhost:8000` and docs at `/docs`.
