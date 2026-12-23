import time

import pytest

from app.classes import (
    H24,
    INFO_STALE,
    STATION_STALE,
    StationInfos,
    StationsMemory,
    StationVelib,
)


def _station(station_id=1, *, last_reported=None, **overrides):
    values = {
        "id": station_id,
        "name": f"Station {station_id}",
        "capacity": 30,
        "bikes_available": 7,
        "last_reported": (
            int(time.time()) - 60 if last_reported is None else last_reported
        ),
        "is_renting": True,
        "is_returning": True,
        "stale": False,
    }
    values.update(overrides)
    return StationVelib(**values)


@pytest.mark.parametrize(
    ("last_update", "ttl", "now", "expected"),
    [
        (0, 3600, 10_000, True),
        (100, 3600, 100, False),
        (100, 3600, 3700, False),
        (100, 3600, 3701, True),
        (100, 0, 101, True),
    ],
)
def test_ttl_is_over(last_update, ttl, now, expected):
    assert StationsMemory.ttl_is_over(last_update, ttl, now) is expected


def test_etat_initial_est_stale():
    memory = StationsMemory()

    assert memory.is_stale() is True
    assert memory.is_infos_stale() is True


def test_check_missing_conserve_l_ordre_et_retire_les_presentes():
    memory = StationsMemory()

    memory.update_stations([_station(2), _station(1)], [4, 3, 1, 2])

    assert memory.missing == [4, 3]


def test_update_stations_met_a_jour_les_flags_et_les_metadonnees():
    memory = StationsMemory()
    now = int(time.time())
    memory.set_update_data(ttl=120, last_update=123)
    memory.set_update_infos(
        last_update=now - 30,
        infos={1: StationInfos(station_id=1, name="Station 1", capacity=30)},
    )

    before = time.time()
    memory.update_stations(
        [
            _station(1),
            _station(2, last_reported=now - STATION_STALE - 60),
        ],
        [1, 2, 3],
    )

    assert memory.last_update == 123
    assert memory.ttl == 120
    assert memory.fetched_at >= before
    assert memory.stale is False
    assert memory.infos_stale is False
    assert memory.missing == [3]
    assert [station.stale for station in memory.stations_status] == [False, True]


def test_is_stale_respecte_le_ttl_minimum_de_900_secondes():
    memory = StationsMemory()
    memory.set_update_data(ttl=1, last_update=1)

    memory.fetched_at = time.time() - INFO_STALE + 60
    assert memory.is_stale() is False

    memory.fetched_at = time.time() - INFO_STALE - 1
    assert memory.is_stale() is True


def test_is_stale_respecte_un_ttl_superieur_a_900_secondes():
    memory = StationsMemory()
    memory.set_update_data(ttl=7200, last_update=1)

    memory.fetched_at = time.time() - 7000
    assert memory.is_stale() is False

    memory.fetched_at = time.time() - 7201
    assert memory.is_stale() is True


def test_is_infos_stale_bascule_apres_24h():
    memory = StationsMemory()
    memory.set_update_data(ttl=3600, last_update=1)
    memory.fetched_at = time.time()

    memory.infos_last_update = int(time.time()) - H24 + 120
    assert memory.is_stale() is False
    assert memory.is_infos_stale() is False

    memory.infos_last_update = int(time.time()) - H24 - 120
    memory.fetched_at = time.time()
    assert memory.is_stale() is False
    assert memory.is_infos_stale() is True


def test_status_serialise_les_stations_et_les_metadonnees():
    memory = StationsMemory()
    memory.set_update_data(ttl=3600, last_update=42)
    memory.update_stations([_station(1)], [1, 2])

    payload = memory.status()

    assert set(payload) == {"last_update", "stale", "stations", "missing"}
    assert payload["last_update"] == 42
    assert payload["stale"] is False
    assert payload["missing"] == [2]
    assert len(payload["stations"]) == 1
    station = payload["stations"][0]
    assert station["id"] == 1
    assert station["name"] == "Station 1"
    assert station["capacity"] == 30
    assert station["bikes_available"] == 7
    assert station["is_renting"] is True
    assert station["is_returning"] is True
    assert station["stale"] is False


def test_set_update_infos_met_a_jour_le_cache():
    memory = StationsMemory()
    infos = {1: StationInfos(station_id=1, name="Station 1", capacity=30)}

    memory.set_update_infos(123, infos)

    assert memory.infos_last_update == 123
    assert memory.get_stations_infos() == infos
