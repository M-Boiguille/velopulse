import asyncio
import time

import httpx
import pytest

from app import main
from app.classes import (
    H24,
    INFO_STALE,
    STATION_STALE,
    Settings,
    StationsMemory,
)
from tests.fakes import (
    VELIB_STATIONS,
    infos_payload,
    status_payload,
)

WATCHED = VELIB_STATIONS

STATION_KEYS = {
    "id",
    "name",
    "capacity",
    "bikes_available",
    "last_reported",
    "is_renting",
    "is_returning",
    "stale",
}

ROOT_KEYS = {"last_update", "stale", "stations", "missing"}


def test_settings_trois_stations_reelles_et_timeout(settings):
    assert len(WATCHED) == 3
    assert len(set(WATCHED)) == 3
    assert set(WATCHED) == {82550543, 237624030, 54000610}
    assert settings.velib_stations == WATCHED
    assert settings.timeout == 3


def test_availability_nominal_200(client, upstream):
    response = client.get("/availability")
    body = response.json()

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/json")
    assert set(body) == ROOT_KEYS
    assert body["missing"] == []
    assert body["stale"] is False
    assert body["last_update"] == upstream.status["lastUpdatedOther"]
    assert [station["id"] for station in body["stations"]] == WATCHED

    infos_sent = {
        station["station_id"]: station for station in upstream.infos["data"]["stations"]
    }
    status_sent = {
        station["station_id"]: station
        for station in upstream.status["data"]["stations"]
    }
    for station in body["stations"]:
        assert set(station) == STATION_KEYS
        info = infos_sent[station["id"]]
        status = status_sent[station["id"]]
        assert station["name"] == info["name"]
        assert station["capacity"] == info["capacity"]
        assert station["bikes_available"] == status["num_bikes_available"]
        assert station["last_reported"] == status["last_reported"]
        assert station["is_renting"] is True
        assert station["is_returning"] is True
        assert station["stale"] is False

    assert len(upstream.infos_calls) == 1
    assert len(upstream.status_calls) == 1


@pytest.mark.parametrize("feed", ["infos", "status"])
def test_availability_202_station_absente_dun_feed(client, upstream, feed):
    present = WATCHED[:-1]
    if feed == "infos":
        upstream.infos = infos_payload(present)
    else:
        upstream.status = status_payload(present)

    response = client.get("/availability")
    body = response.json()

    assert response.status_code == 202
    assert response.headers["content-type"].startswith("application/json")
    assert body["missing"] == [WATCHED[-1]]
    assert [station["id"] for station in body["stations"]] == present
    assert body["last_update"] == upstream.status["lastUpdatedOther"]


def test_missing_conserve_l_ordre_des_stations_surveillees(client, upstream):
    upstream.status = status_payload(WATCHED[:1])

    response = client.get("/availability")

    assert response.status_code == 202
    assert response.json()["missing"] == WATCHED[1:]


def test_toutes_les_stations_absentes_202(client, upstream):
    upstream.infos = infos_payload([])
    upstream.status = status_payload([])

    response = client.get("/availability")
    body = response.json()

    assert response.status_code == 202
    assert body["stations"] == []
    assert body["missing"] == WATCHED
    assert body["last_update"] == upstream.status["lastUpdatedOther"]


def test_champs_optionnels_amont_ont_un_defaut_permissif(client, upstream):
    for station in upstream.infos["data"]["stations"]:
        del station["name"]
        del station["capacity"]
    for station in upstream.status["data"]["stations"]:
        del station["is_renting"]
        del station["is_returning"]

    response = client.get("/availability")
    body = response.json()

    assert response.status_code == 200
    for station in body["stations"]:
        assert station["name"] == "Nom de station introuvable"
        assert station["capacity"] == -1
        assert station["is_renting"] is False
        assert station["is_returning"] is False


@pytest.mark.parametrize(
    ("field", "value", "detail"),
    [
        ("infos", httpx.ReadTimeout("slow"), "Upstream timeout"),
        ("status", httpx.ReadTimeout("slow"), "Upstream timeout"),
        ("infos", httpx.ConnectError("dns"), "Upstream unreachable"),
        ("infos", httpx.Response(500, json={"error": "boom"}), "Upstream HTTP 500"),
        ("status", httpx.Response(503), "Upstream HTTP 503"),
        ("infos", httpx.Response(404), "Upstream HTTP 404"),
        (
            "infos",
            httpx.Response(200, content=b"<html>not json</html>"),
            "Upstream invalid JSON",
        ),
        (
            "status",
            httpx.Response(200, content=b"<html>not json</html>"),
            "Upstream invalid JSON",
        ),
        (
            "infos",
            {"ttl": 3600, "lastUpdatedOther": 0, "data": {"stations": "nope"}},
            "Invalid schema (UpdatedInfos)",
        ),
        (
            "status",
            {"ttl": 3600, "lastUpdatedOther": 0, "data": {"stations": "nope"}},
            "Invalid schema (UpdatedStatus)",
        ),
        (
            "infos",
            {"ttl": 3600, "lastUpdatedOther": 0, "data": {}},
            "Invalid schema (UpdatedInfos)",
        ),
        (
            "infos",
            {"ttl": 3600, "data": {"stations": []}},
            "Invalid schema (UpdatedInfos)",
        ),
        (
            "infos",
            {
                "ttl": 3600,
                "lastUpdatedOther": 0,
                "data": {"stations": [{"station_id": 1, "capacity": "beaucoup"}]},
            },
            "Invalid schema (UpdatedInfos)",
        ),
        (
            "status",
            {"ttl": 3600, "data": {"stations": []}},
            "Invalid schema (UpdatedStatus)",
        ),
    ],
)
def test_erreurs_upstream_503_json(client, upstream, field, value, detail):
    setattr(upstream, field, value)

    response = client.get("/availability")

    assert response.status_code == 503
    assert response.json() == {"detail": detail}


def test_champ_station_invalide_503(client, upstream):
    upstream.status["data"]["stations"][0]["num_bikes_available"] = "beaucoup"

    response = client.get("/availability")

    assert response.status_code == 503
    assert response.json() == {"detail": "Invalid schema (UpdatedStatus)"}


def test_station_sans_last_reported_503(client, upstream):
    del upstream.status["data"]["stations"][0]["last_reported"]

    response = client.get("/availability")

    assert response.status_code == 503
    assert response.json() == {"detail": "Invalid schema (UpdatedStatus)"}


@pytest.mark.parametrize(
    ("age", "expected"),
    [
        (STATION_STALE - 60, False),
        (STATION_STALE + 60, True),
    ],
)
def test_station_stale_selon_last_reported(client, upstream, age, expected):
    upstream.status = status_payload(age=age)

    response = client.get("/availability")
    body = response.json()

    assert response.status_code == 200
    assert body["stale"] is False
    assert all(station["stale"] is expected for station in body["stations"])


def test_flags_upstream_convertis_en_booleens(client, upstream):
    upstream.status = status_payload(is_renting=0, is_returning=1)

    stations = client.get("/availability").json()["stations"]

    assert all(station["is_renting"] is False for station in stations)
    assert all(station["is_returning"] is True for station in stations)


def test_champs_amont_supplementaires_ignores(client, upstream):
    upstream.infos["extra"] = "ignore"
    upstream.status["extra"] = "ignore"
    upstream.status["data"]["stations"][0]["extra"] = "ignore"

    response = client.get("/availability")

    assert response.status_code == 200
    assert "extra" not in response.json()["stations"][0]


def test_cache_servi_sans_refetch(client, upstream, memory):
    first = client.get("/availability")
    second = client.get("/availability")

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json() == second.json()
    assert first.json()["last_update"] == upstream.status["lastUpdatedOther"]
    assert memory.stale is False
    assert len(upstream.infos_calls) == 1
    assert len(upstream.status_calls) == 1


def test_cache_status_expire_et_infos_reste_en_cache(client, upstream, memory):
    assert client.get("/availability").status_code == 200
    assert memory.ttl == upstream.status["ttl"]

    cache_ttl = max(INFO_STALE, memory.ttl)
    memory.fetched_at -= cache_ttl + 1
    upstream.status["lastUpdatedOther"] += 60

    response = client.get("/availability")

    assert response.status_code == 200
    assert response.json()["last_update"] == upstream.status["lastUpdatedOther"]
    assert len(upstream.infos_calls) == 1
    assert len(upstream.status_calls) == 2


def test_cache_infos_expire_apres_24h(client, upstream, memory):
    assert client.get("/availability").status_code == 200
    assert memory.infos_last_update == upstream.infos["lastUpdatedOther"]

    cache_ttl = max(INFO_STALE, memory.ttl)
    memory.fetched_at -= cache_ttl + 1
    memory.infos_last_update = int(time.time()) - H24 - 120

    response = client.get("/availability")

    assert response.status_code == 200
    assert len(upstream.infos_calls) == 2
    assert len(upstream.status_calls) == 2


def test_cache_infos_fraiches_a_la_limite_24h_non_refetch(client, upstream, memory):
    assert client.get("/availability").status_code == 200

    memory.infos_last_update = int(time.time()) - H24 + 120
    cache_ttl = max(INFO_STALE, memory.ttl)
    memory.fetched_at -= cache_ttl + 1
    upstream.status["lastUpdatedOther"] += 60

    response = client.get("/availability")

    assert response.status_code == 200
    assert response.json()["last_update"] == upstream.status["lastUpdatedOther"]
    assert len(upstream.infos_calls) == 1
    assert len(upstream.status_calls) == 2


def test_cache_expire_et_upstream_ko_renvoie_503_sans_servir_le_cache(
    client, upstream, memory
):
    assert client.get("/availability").status_code == 200

    cache_ttl = max(INFO_STALE, memory.ttl)
    memory.fetched_at -= cache_ttl + 1
    upstream.fail = lambda request: httpx.Response(503)

    response = client.get("/availability")

    assert response.status_code == 503
    assert response.json() == {"detail": "Upstream HTTP 503"}


def test_echec_upstream_ne_modifie_pas_le_cache(client, upstream, memory):
    upstream.fail = lambda request: httpx.Response(500)

    assert client.get("/availability").status_code == 503
    assert len(upstream.calls) == 1
    assert memory.stations_status == []
    assert memory.fetched_at == 0.0

    upstream.fail = None
    response = client.get("/availability")

    assert response.status_code == 200
    assert len(upstream.calls) == 3


def test_echec_status_apres_infos_conserve_le_cache_infos(client, upstream, memory):
    upstream.status = {
        "ttl": 3600,
        "lastUpdatedOther": 0,
        "data": {"stations": "nope"},
    }

    assert client.get("/availability").status_code == 503
    assert memory.stations_infos
    assert memory.stations_status == []
    assert len(upstream.infos_calls) == 1
    assert len(upstream.status_calls) == 1

    upstream.status = status_payload()
    response = client.get("/availability")

    assert response.status_code == 200
    assert len(upstream.infos_calls) == 1
    assert len(upstream.status_calls) == 2


def test_cache_202_partiel_est_servi_sans_refetch(client, upstream):
    upstream.status = status_payload(WATCHED[:2])

    first = client.get("/availability")
    second = client.get("/availability")

    assert first.status_code == 202
    assert second.status_code == 202
    assert first.json() == second.json()
    assert first.json()["missing"] == [WATCHED[-1]]
    assert len(upstream.infos_calls) == 1
    assert len(upstream.status_calls) == 1


def test_status_sans_ttl_utilise_3600_par_defaut(client, upstream, memory):
    del upstream.status["ttl"]

    response = client.get("/availability")

    assert response.status_code == 200
    assert memory.ttl == 3600
    assert memory.last_update == upstream.status["lastUpdatedOther"]


def test_last_update_et_infos_last_update_proviennent_de_leur_feed(client, upstream, memory):
    infos_update = int(time.time()) - 120
    status_update = int(time.time()) - 60
    upstream.infos["lastUpdatedOther"] = infos_update
    upstream.status["lastUpdatedOther"] = status_update

    response = client.get("/availability")

    assert response.status_code == 200
    assert response.json()["last_update"] == status_update
    assert memory.last_update == status_update
    assert memory.infos_last_update == infos_update


def test_ordre_des_stations_suit_la_configuration_meme_si_feeds_desordonnes(
    client, upstream
):
    upstream.infos = infos_payload(list(reversed(WATCHED)))
    upstream.status = status_payload([WATCHED[1], WATCHED[2], WATCHED[0]])

    response = client.get("/availability")

    assert response.status_code == 200
    assert [station["id"] for station in response.json()["stations"]] == WATCHED


def test_stations_amont_hors_configuration_ignorees(client, upstream):
    upstream.infos = infos_payload([*WATCHED, 999999])
    upstream.status = status_payload([999999, *WATCHED])

    response = client.get("/availability")
    body = response.json()

    assert response.status_code == 200
    assert [station["id"] for station in body["stations"]] == WATCHED
    assert body["missing"] == []


def test_stations_surveillees_peuvent_venir_de_la_configuration(client, upstream):
    configured = [WATCHED[2], WATCHED[0]]
    custom_settings = Settings(
        _env_file=None,
        version="v0.1.0",
        timeout=3,
        velib_stations=configured,
    )
    main.app.dependency_overrides[main.get_settings] = lambda: custom_settings

    response = client.get("/availability")
    body = response.json()

    assert response.status_code == 200
    assert [station["id"] for station in body["stations"]] == configured
    assert body["missing"] == []


def test_station_invalide_au_merge_renvoie_invalid_schema_stationvelib(
    client, upstream, memory
):
    upstream.status["data"]["stations"][0]["is_renting"] = 2

    response = client.get("/availability")

    assert response.status_code == 503
    assert response.json() == {"detail": "Invalid schema (StationVelib)"}
    assert memory.stations_infos
    assert memory.stations_status == []
    assert memory.fetched_at == 0.0


def test_echec_refresh_preserve_le_cache_precedent(client, upstream, memory):
    assert client.get("/availability").status_code == 200
    previous_stations = [station.model_dump() for station in memory.stations_status]
    previous_last_update = memory.last_update
    previous_infos_last_update = memory.infos_last_update

    cache_ttl = max(INFO_STALE, memory.ttl)
    memory.fetched_at -= cache_ttl + 1
    upstream.fail = lambda request: httpx.Response(503)

    failed = client.get("/availability")

    assert failed.status_code == 503
    assert [station.model_dump() for station in memory.stations_status] == (
        previous_stations
    )
    assert memory.last_update == previous_last_update
    assert memory.infos_last_update == previous_infos_last_update

    upstream.fail = None
    upstream.status["lastUpdatedOther"] += 60
    recovered = client.get("/availability")

    assert recovered.status_code == 200
    assert recovered.json()["last_update"] == upstream.status["lastUpdatedOther"]
    assert len(upstream.infos_calls) == 1
    assert len(upstream.status_calls) == 3


def test_refresh_concurrent_ne_fetch_qu_un_seul_cycle_upstream():
    calls = []

    async def handler(request):
        calls.append(str(request.url))
        await asyncio.sleep(0.02)
        if str(request.url) == main.STATIONS_INFOS_URL:
            return httpx.Response(200, json=infos_payload())
        if str(request.url) == main.STATIONS_STATUS_URL:
            return httpx.Response(200, json=status_payload())
        return httpx.Response(404)

    async def scenario():
        custom_settings = Settings(
            _env_file=None,
            version="v0.1.0",
            timeout=3,
            velib_stations=VELIB_STATIONS,
        )
        memory = StationsMemory()
        refresh_lock = asyncio.Lock()
        transport = httpx.MockTransport(handler)
        async with httpx.AsyncClient(transport=transport) as http_client:
            results = await asyncio.gather(
                *(
                    main.get_status(
                        http_client, memory, refresh_lock, custom_settings
                    )
                    for _ in range(5)
                )
            )
        return results, memory

    results, memory = asyncio.run(scenario())

    assert all(result == results[0] for result in results)
    assert results[0]["missing"] == []
    assert results[0]["stale"] is False
    assert calls.count(main.STATIONS_INFOS_URL) == 1
    assert calls.count(main.STATIONS_STATUS_URL) == 1
    assert memory.stale is False
