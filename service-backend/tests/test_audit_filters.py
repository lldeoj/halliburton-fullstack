from fastapi.testclient import TestClient
from main import app
from app.database import init_db
from app import database
import os
import jwt


JWT_SECRET = os.getenv('JWT_SECRET', 'please-change-this-secret-to-a-long-random-value-please-2026-07-16')


def auth_headers(role: str = 'ADMIN'):
    token = jwt.encode({'role': role}, JWT_SECRET, algorithm='HS512')
    return {'X-TOKEN': token, 'x-user-role': role.lower()}


def test_audit_endpoint_filters_by_actor_and_action(tmp_path, monkeypatch):
    dbfile = tmp_path / "audit.db"
    monkeypatch.setenv('DATABASE_URL', f'sqlite:///{dbfile}')
    database.init_db()

    client = TestClient(app)

    client.post('/api/applications', json={'name': 'audit-app'})
    client.post('/api/releases', json={'application_id': 1, 'version': '1.0.0', 'env': 'DEV', 'evidence_url': 'http://example/report-PASS'})

    client.post('/api/releases/1/approve', json={'release_id': 1, 'approver_email': 'analista@test.com', 'outcome': 'APPROVE', 'notes': 'ok'}, headers=auth_headers('ADMIN'))

    response = client.get('/api/audit', params={'actor': 'analista@test.com', 'action': 'approve'}, headers=auth_headers('ADMIN'))
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]['actor'] == 'analista@test.com'
    assert data[0]['action'] == 'approve'
