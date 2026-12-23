import asyncio
import json
import logging

import httpx
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from pydantic_settings import SettingsError

from app import main
from app.classes import Settings
from tests.fakes import VELIB_STATIONS

ENV_VARIABLES = ("VERSION", "VELIB_STATIONS", "TIMEOUT")


@pytest.fixture
def env_files(tmp_path):
    contents = {
        ".env.stations": 'VERSION="v0.1.0"\nTIMEOUT=3\n',
        ".env.timeout": (
            f'VERSION="v0.1.0"\nVELIB_STATIONS={json.dumps(VELIB_STATIONS)}\n'
        ),
        ".env.version": f"VELIB_STATIONS={json.dumps(VELIB_STATIONS)}\nTIMEOUT=3\n",
    }
    paths = {}
    for filename, content in contents.items():
        path = tmp_path / filename
        path.write_text(content, encoding="utf-8")
        paths[filename] = path
    return paths


@pytest.fixture
def valid_env(monkeypatch):
    monkeypatch.setenv("VERSION", "v0.1.0")
    monkeypatch.setenv("VELIB_STATIONS", json.dumps(VELIB_STATIONS))
    monkeypatch.setenv("TIMEOUT", "3")


@pytest.fixture
def clean_env(monkeypatch):
    for key in ENV_VARIABLES:
        monkeypatch.delenv(key, raising=False)
    return monkeypatch


def _lifespan_startup():
    async def run():
        try:
            async with main.lifespan(main.app):
                pass
        finally:
            client = getattr(main.app.state, "http_client", None)
            if client is not None and not client.is_closed:
                await client.aclose()

    return run()


def _use_env_file(monkeypatch, env_file):
    settings_cls = Settings

    def load_settings():
        return settings_cls(_env_file=env_file)

    monkeypatch.setattr(main, "Settings", load_settings)


def test_settings_defaults_sentinelles(clean_env):
    settings = Settings(_env_file=None)

    assert settings.velib_stations == []
    assert settings.timeout == -1
    assert settings.version == ""


def test_settings_lit_les_variables_denv(valid_env):
    settings = Settings(_env_file=None)

    assert settings.version == "v0.1.0"
    assert settings.velib_stations == VELIB_STATIONS
    assert settings.timeout == 3


@pytest.mark.parametrize("value", ["pas-une-liste", '["a"]'])
def test_settings_refuse_une_liste_de_stations_invalide(monkeypatch, value):
    monkeypatch.setenv("VELIB_STATIONS", value)

    with pytest.raises((SettingsError, ValidationError)):
        Settings(_env_file=None)


@pytest.mark.parametrize(
    ("filename", "expected_version", "expected_stations", "expected_timeout"),
    [
        (".env.stations", "v0.1.0", [], 3),
        (".env.timeout", "v0.1.0", VELIB_STATIONS, -1),
        (".env.version", "", VELIB_STATIONS, 3),
    ],
)
def test_settings_lit_les_trois_fichiers_env_variantes(
    clean_env,
    env_files,
    filename,
    expected_version,
    expected_stations,
    expected_timeout,
):
    settings = Settings(_env_file=env_files[filename])

    assert settings.version == expected_version
    assert settings.velib_stations == expected_stations
    assert settings.timeout == expected_timeout


@pytest.mark.parametrize(
    ("filename", "expected_error"),
    [
        (".env.stations", r"VELIB_STATIONS=\[<int>\]"),
        (".env.version", r"VERSION='<str>'"),
        (None, r"VELIB_STATIONS=\[<int>\]"),
    ],
)
def test_lifespan_refuse_config_incomplete_ou_absente(
    clean_env, monkeypatch, env_files, filename, expected_error
):
    env_file = None if filename is None else env_files[filename]
    _use_env_file(monkeypatch, env_file)

    with pytest.raises(RuntimeError, match=expected_error):
        asyncio.run(_lifespan_startup())


def test_lifespan_avec_env_timeout_absent_bascule_sur_3_secondes(
    clean_env, monkeypatch, env_files, caplog
):
    _use_env_file(monkeypatch, env_files[".env.timeout"])

    with (
        caplog.at_level(logging.WARNING, logger="app.main"),
        TestClient(main.app) as client,
    ):
        settings = client.app.state.settings
        assert settings.timeout == 3
        assert settings.version == "v0.1.0"
        assert settings.velib_stations == VELIB_STATIONS
        assert client.app.state.http_client.timeout == httpx.Timeout(3)

    assert "Fallback on '3 seconds'" in caplog.text


def test_lifespan_configure_le_timeout_du_client_http(valid_env, monkeypatch):
    monkeypatch.setenv("TIMEOUT", "7")

    with TestClient(main.app) as client:
        assert client.app.state.settings.timeout == 7
        assert client.app.state.http_client.timeout == httpx.Timeout(7)


def test_lifespan_ferme_le_client_http(valid_env):
    with TestClient(main.app) as client:
        http_client = client.app.state.http_client
        assert http_client.is_closed is False

    assert http_client.is_closed is True
