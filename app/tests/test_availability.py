import httpx
import pytest

from app import main
from app.classes import INFO_STALE, STATION_STALE
from app.tests.fakes import infos_payload, status_payload

WATCHED = main.WATCHED_STATIONS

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


def test_trois_stations_reelles_surveillees():
    assert len(WATCHED) == 3
    assert len(set(WATCHED)) == 3
    assert set(WATCHED) == {82550543, 237624030, 54000610}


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
        station["station_id"]: station
        for station in upstream.infos["data"]["stations"]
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
            {"ttl": 3600, "lastUpdatedOther": 0, "data": {"stations": "nope"}},
            "Invalid schema (UpdatedStatus)",
        ),
        (
            "infos",
            {"ttl": 3600, "lastUpdatedOther": 0, "data": {}},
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


def test_cache_servi_sans_refetch(client, upstream):
    first = client.get("/availability")
    second = client.get("/availability")

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json() == second.json()
    assert len(upstream.infos_calls) == 1
    assert len(upstream.status_calls) == 1


def test_cache_expire_declenche_un_refetch(client, upstream):
    first = client.get("/availability")
    assert first.status_code == 200
    assert main.memory.ttl == upstream.status["ttl"]

    cache_ttl = max(INFO_STALE, main.memory.ttl)
    main.memory.fetched_at -= cache_ttl + 1
    upstream.status["lastUpdatedOther"] += 60

    second = client.get("/availability")

    assert second.status_code == 200
    assert second.json()["last_update"] == upstream.status["lastUpdatedOther"]
    assert len(upstream.infos_calls) == 2
    assert len(upstream.status_calls) == 2


def test_cache_expire_et_upstream_ko_renvoie_503_sans_servir_le_cache(client, upstream):
    assert client.get("/availability").status_code == 200

    cache_ttl = max(INFO_STALE, main.memory.ttl)
    main.memory.fetched_at -= cache_ttl + 1
    upstream.fail = lambda request: httpx.Response(503)

    response = client.get("/availability")

    assert response.status_code == 503
    assert response.json() == {"detail": "Upstream HTTP 503"}


def test_echec_upstream_ne_modifie_pas_le_cache(client, upstream):
    upstream.fail = lambda request: httpx.Response(500)

    assert client.get("/availability").status_code == 503
    assert len(upstream.calls) == 1

    upstream.fail = None
    response = client.get("/availability")

    assert response.status_code == 200
    assert len(upstream.calls) == 3
