from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
resp = client.post('/api/applications', json={'name': 'app1'})
print('status', resp.status_code)
try:
    print('json:', resp.json())
except Exception:
    print('text:', resp.text)
