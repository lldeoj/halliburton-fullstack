import os
import jwt
import pytest
from fastapi.testclient import TestClient
from main import app
from app import database


JWT_SECRET = os.getenv('JWT_SECRET', 'please-change-this-secret-to-a-long-random-value-please-2026-07-16')


def auth_headers(role: str = 'ADMIN'):
    token = jwt.encode({'role': role}, JWT_SECRET, algorithm='HS512')
    return {'X-TOKEN': token, 'x-user-role': role.lower()}


@pytest.fixture(autouse=True)
def setup_db(tmp_path, monkeypatch):
    dbfile = tmp_path / "test_integration.db"
    monkeypatch.setenv('DATABASE_URL', f'sqlite:///{dbfile}')
    database.init_db()
    yield


def test_create_approve_promote_flow():
    client = TestClient(app)

    # Create application
    r_app = client.post('/api/applications', json={'name': 'integration-app'})
    assert r_app.status_code == 200
    app_obj = r_app.json()

    # Create release in PRE-PROD with evidence that passes scoring
    r_rel = client.post('/api/releases', json={'application_id': app_obj['id'], 'version': '9.9.0', 'env': 'PRE-PROD', 'evidence_url': 'http://example/report-PASS'})
    assert r_rel.status_code == 200
    rel = r_rel.json()

    # Approve the release (with auth headers)
    r_approve = client.post(f"/api/releases/{rel['id']}/approve", json={'release_id': rel['id'], 'approver_email': 'approver@test.com', 'outcome': 'APPROVE', 'notes': 'OK'}, headers=auth_headers('ADMIN'))
    assert r_approve.status_code == 200

    # Promote to PROD
    r_promote = client.post(f"/api/releases/{rel['id']}/promote", json={'target_env': 'PROD'})
    assert r_promote.status_code == 200

    # Verify release is deployed
    r_list = client.get('/api/releases')
    assert r_list.status_code == 200
    deployed = next((x for x in r_list.json() if x['id'] == rel['id']), None)
    assert deployed is not None
    assert deployed['status'] == 'DEPLOYED'
