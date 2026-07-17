import pytest
from fastapi.testclient import TestClient
from main import app
from app.database import init_db, engine
from app import database
from app.businessRules.promotion_rules import PromotionRules
from app import models
import os
import jwt


JWT_SECRET = os.getenv('JWT_SECRET', 'please-change-this-secret-to-a-long-random-value-please-2026-07-16')


def auth_headers(role: str = 'ADMIN'):
    token = jwt.encode({'role': role}, JWT_SECRET, algorithm='HS512')
    return {'X-TOKEN': token, 'x-user-role': role.lower()}


@pytest.fixture(autouse=True)
def setup_db(tmp_path, monkeypatch):
    # use a temporary sqlite file for tests
    dbfile = tmp_path / "test.db"
    monkeypatch.setenv('DATABASE_URL', f'sqlite:///{dbfile}')
    # reinitialize engine
    database.init_db()
    yield


def test_score_rules_and_promote():
    client = TestClient(app)
    # create application
    r = client.post('/api/applications', json={'name': 'app1'})
    assert r.status_code == 200
    app_obj = r.json()

    # create release
    r2 = client.post('/api/releases', json={'application_id': app_obj['id'], 'version': '1.0.0', 'env': 'DEV', 'evidence_url': 'http://example/report-PASS'})
    assert r2.status_code == 200
    rel = r2.json()

    # score
    r3 = client.get(f"/api/releases/{rel['id']}/score")
    assert r3.status_code == 200
    assert r3.json()['score'] >= 80

    # promote DEV -> PRE-PROD allowed
    r4 = client.post(f"/api/releases/{rel['id']}/promote", json={'target_env': 'PRE-PROD'})
    assert r4.status_code == 200


def test_approval_updates_release_status_for_prod():
    client = TestClient(app)

    app_response = client.post('/api/applications', json={'name': 'app2'})
    assert app_response.status_code == 200
    app_obj = app_response.json()

    release_response = client.post('/api/releases', json={'application_id': app_obj['id'], 'version': '2.0.0', 'env': 'PROD', 'evidence_url': 'http://example/report-PASS'})
    assert release_response.status_code == 200
    release = release_response.json()

    approval_response = client.post(f"/api/releases/{release['id']}/approve", json={'release_id': release['id'], 'approver_email': 'analista@test.com', 'outcome': 'APPROVE', 'notes': 'Looks good'}, headers=auth_headers('ADMIN'))
    assert approval_response.status_code == 200

    updated_release_response = client.get(f"/api/releases")
    assert updated_release_response.status_code == 200
    updated_release = next(item for item in updated_release_response.json() if item['id'] == release['id'])
    assert updated_release['status'] == 'DEPLOYED'


def test_approval_does_not_change_status_for_non_prod_release():
    client = TestClient(app)

    app_response = client.post('/api/applications', json={'name': 'app2-non-prod'})
    assert app_response.status_code == 200
    app_obj = app_response.json()

    release_response = client.post('/api/releases', json={'application_id': app_obj['id'], 'version': '2.1.0', 'env': 'DEV', 'evidence_url': 'http://example/report-PASS'})
    assert release_response.status_code == 200
    release = release_response.json()

    approval_response = client.post(f"/api/releases/{release['id']}/approve", json={'release_id': release['id'], 'approver_email': 'analista@test.com', 'outcome': 'APPROVE', 'notes': 'Looks good'}, headers=auth_headers('ADMIN'))
    assert approval_response.status_code == 200

    updated_release_response = client.get(f"/api/releases")
    assert updated_release_response.status_code == 200
    updated_release = next(item for item in updated_release_response.json() if item['id'] == release['id'])
    assert updated_release['status'] == 'PENDING'


def test_promotion_rules_dev_allowed():
    """Test Rule 1: DEV environment can always be promoted to PRE-PROD."""
    allowed, error_msg = PromotionRules.can_promote_from_dev()
    assert allowed is True
    assert error_msg is None


def test_promotion_rules_pre_prod_insufficient_approvals():
    """Test Rule 2: PRE-PROD requires minimum approvals."""
    policy = {'minApprovals': 2, 'minScore': 70, 'freezeWindows': [], 'timezone': 'UTC'}
    
    # Only 1 approval when 2 required
    allowed, error_msg = PromotionRules.can_promote_from_pre_prod(
        approvals_count=1,
        release_score=80,
        policy=policy
    )
    assert allowed is False
    assert 'approvals' in error_msg.lower()


def test_promotion_rules_pre_prod_insufficient_score():
    """Test Rule 2: PRE-PROD requires minimum score."""
    policy = {'minApprovals': 1, 'minScore': 70, 'freezeWindows': [], 'timezone': 'UTC'}
    
    # Score below threshold
    allowed, error_msg = PromotionRules.can_promote_from_pre_prod(
        approvals_count=1,
        release_score=50,
        policy=policy
    )
    assert allowed is False
    assert 'score' in error_msg.lower()


def test_promotion_rules_pre_prod_valid():
    """Test Rule 2: PRE-PROD can be promoted when requirements are met (outside freeze window)."""
    policy = {'minApprovals': 1, 'minScore': 70, 'freezeWindows': [], 'timezone': 'UTC'}
    
    # All requirements met
    allowed, error_msg = PromotionRules.can_promote_from_pre_prod(
        approvals_count=1,
        release_score=80,
        policy=policy
    )
    assert allowed is True
    assert error_msg is None


def test_already_deployed_release():
    """Test that promoting an already deployed release returns an error."""
    client = TestClient(app)
    
    # Create application and release
    app_response = client.post('/api/applications', json={'name': 'app3'})
    assert app_response.status_code == 200
    app_obj = app_response.json()

    release_response = client.post('/api/releases', json={'application_id': app_obj['id'], 'version': '3.0.0', 'env': 'DEV', 'evidence_url': 'http://example/report-PASS'})
    assert release_response.status_code == 200
    release = release_response.json()

    # First promotion - should succeed
    r1 = client.post(f"/api/releases/{release['id']}/promote", json={'target_env': 'PRE-PROD'})
    assert r1.status_code == 200
    
    # Second promotion attempt - should fail because already deployed
    r2 = client.post(f"/api/releases/{release['id']}/promote", json={'target_env': 'PROD'})
    assert r2.status_code == 400
    
    # Check for standard error format { code, message, details }
    error_response = r2.json()
    assert error_response.get('code') == 'ALREADY_DEPLOYED'
    assert 'already deployed' in error_response.get('message', '').lower()


def test_unique_constraint_violation():
    """Test that duplicate release creation returns standardized error."""
    client = TestClient(app)
    
    # Create application
    app_response = client.post('/api/applications', json={'name': 'app4'})
    assert app_response.status_code == 200
    app_obj = app_response.json()

    # Create first release
    r1 = client.post('/api/releases', json={'application_id': app_obj['id'], 'version': '4.0.0', 'env': 'DEV', 'evidence_url': 'http://test'})
    assert r1.status_code == 200

    # Try to create duplicate release (same app, version, env)
    r2 = client.post('/api/releases', json={'application_id': app_obj['id'], 'version': '4.0.0', 'env': 'DEV', 'evidence_url': 'http://test2'})
    assert r2.status_code in [400, 409]  # Either 400 or 409 Conflict
    
    # Check for standard error format { code, message, details }
    # FastAPI wraps it in { detail } so we extract that
    response_data = r2.json()
    error_response = response_data.get('detail', response_data)
    
    assert error_response.get('code') == 'UNIQUE_CONSTRAINT_VIOLATION'
    assert 'duplicate' in error_response.get('message', '').lower() or 'already exists' in error_response.get('message', '').lower()
