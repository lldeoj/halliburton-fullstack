import pytest
from fastapi.testclient import TestClient
from main import app
from ..app.database.database import init_db, engine
from ..app.database import database
import os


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
