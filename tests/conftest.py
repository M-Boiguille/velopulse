import json

import pytest
from fastapi.testclient import TestClient

from app import main
from tests.fakes import (
    VELIB_STATIONS,
    FakeUpstream,
    http_client_override,
)


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("VERSION", "v0.1.0")
    monkeypatch.setenv("VELIB_STATIONS", json.dumps(VELIB_STATIONS))
    monkeypatch.setenv("TIMEOUT", "3")
    main.app.dependency_overrides.clear()
    with TestClient(main.app) as test_client:
        yield test_client
    main.app.dependency_overrides.clear()


@pytest.fixture
def settings(client):
    return client.app.state.settings


@pytest.fixture
def memory(client):
    return client.app.state.memory


@pytest.fixture
def upstream(client):
    fake = FakeUpstream()
    main.app.dependency_overrides[main.get_http_client] = http_client_override(fake)
    yield fake
    main.app.dependency_overrides.pop(main.get_http_client, None)
