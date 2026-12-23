import asyncio

import pytest
from fastapi.testclient import TestClient

from app import main
from app.classes import StationsMemory
from app.tests.fakes import FakeUpstream, http_client_override


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(main, "memory", StationsMemory())
    monkeypatch.setattr(main, "refresh_lock", asyncio.Lock())
    return TestClient(main.app)


@pytest.fixture
def upstream(client):
    fake = FakeUpstream()
    main.app.dependency_overrides[main.get_http_client] = http_client_override(fake)
    yield fake
    main.app.dependency_overrides.pop(main.get_http_client, None)
