from fastapi.testclient import TestClient
from main import VERSION, app

client = TestClient(app)


def test_ep_version():
    response = client.get("/version")
    assert response.status_code == 200
    assert response.json() == {"version": (VERSION if VERSION != None else "v0.1.0")}


def test_ep_healthz():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
