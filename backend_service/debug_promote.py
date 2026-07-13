from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
ra = client.post('/api/applications', json={'name': 'app1'})
print('app create', ra.status_code, ra.json())
rb = client.post('/api/releases', json={'application_id': ra.json()['id'], 'version': '1.0.0', 'env': 'DEV', 'evidence_url': 'http://example/report-PASS'})
print('release create', rb.status_code, rb.json())
rp = client.post(f"/api/releases/{rb.json()['id']}/promote", json={'target_env': 'PRE-PROD'})
print('promote status', rp.status_code)
try:
    print('promote json', rp.json())
except Exception:
    print('promote text', rp.text)
