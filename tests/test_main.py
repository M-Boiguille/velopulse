import httpx

from app import main
from app.classes import Settings
from tests.fakes import VELIB_STATIONS


def test_ep_version(client, settings):
    response = client.get("/version")
    assert response.status_code == 200
    assert response.json() == {"version": settings.version}
    assert settings.version == "v0.1.0"


def test_ep_version_utilise_les_settings_injectes(client, upstream):
    custom_settings = Settings(
        _env_file=None,
        version="v9.9.9",
        velib_stations=VELIB_STATIONS,
        timeout=3,
    )
    main.app.dependency_overrides[main.get_settings] = lambda: custom_settings

    response = client.get("/version")

    assert response.status_code == 200
    assert response.json() == {"version": "v9.9.9"}
    assert upstream.calls == []


def test_ep_healthz(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ep_healthz_sans_upstream(client, upstream):
    upstream.fail = lambda request: httpx.ConnectError("boom")

    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert upstream.calls == []
