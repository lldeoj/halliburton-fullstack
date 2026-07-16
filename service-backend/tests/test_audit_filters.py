from fastapi.testclient import TestClient
from main import app
from app.database import init_db
from app import database
import os


def test_audit_endpoint_filters_by_actor_and_action(tmp_path, monkeypatch):
    dbfile = tmp_path / "audit.db"
    monkeypatch.setenv('DATABASE_URL', f'sqlite:///{dbfile}')
    database.init_db()

    client = TestClient(app)

    client.post('/api/applications', json={'name': 'audit-app'})
    client.post('/api/releases', json={'application_id': 1, 'version': '1.0.0', 'env': 'DEV', 'evidence_url': 'http://example/report-PASS'})

    client.post('/api/releases/1/approve', json={'release_id': 1, 'approver_email': 'analista@test.com', 'outcome': 'APPROVE', 'notes': 'ok'})

    response = client.get('/api/audit', params={'actor': 'analista@test.com', 'action': 'approve'})
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]['actor'] == 'analista@test.com'
    assert data[0]['action'] == 'approve'
