from fastapi.testclient import TestClient

from app.main import VERSION, app

client = TestClient(app)


def test_ep_version():
    response = client.get("/version")
    assert response.status_code == 200
    assert response.json() == {"version": VERSION}


def test_ep_healthz():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
