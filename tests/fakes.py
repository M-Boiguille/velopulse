"""Fixtures et faux upstream pour tester /availability sans réseau réel."""

import time

import httpx

from app import main

VELIB_STATIONS = [82550543, 237624030, 54000610]
FAKE_TIMEOUT = 3


def infos_payload(ids=None, *, ttl=3600, last_updated_age=30):
    if ids is None:
        ids = VELIB_STATIONS
    return {
        "ttl": ttl,
        "lastUpdatedOther": int(time.time()) - last_updated_age,
        "data": {
            "stations": [
                {
                    "station_id": station_id,
                    "name": f"Station {station_id}",
                    "capacity": 30,
                    "coord": {"lat": 48.85, "lon": 2.35},
                }
                for station_id in ids
            ]
        },
    }


def status_payload(
    ids=None,
    *,
    age=60,
    ttl=3600,
    last_updated_age=30,
    bikes=7,
    is_renting=1,
    is_returning=1,
):
    if ids is None:
        ids = VELIB_STATIONS
    now = int(time.time())
    return {
        "ttl": ttl,
        "lastUpdatedOther": now - last_updated_age,
        "data": {
            "stations": [
                {
                    "station_id": station_id,
                    "num_bikes_available": bikes,
                    "last_reported": now - age,
                    "is_renting": is_renting,
                    "is_returning": is_returning,
                    "num_docks_available": 12,
                }
                for station_id in ids
            ]
        },
    }


def _to_response(value):
    if isinstance(value, Exception):
        raise value
    if isinstance(value, httpx.Response):
        return value
    return httpx.Response(200, json=value)


class FakeUpstream:
    def __init__(self, infos=None, status=None):
        self.infos = infos_payload() if infos is None else infos
        self.status = status_payload() if status is None else status
        self.calls = []
        self.fail = None

    def handler(self, request):
        self.calls.append(str(request.url))
        if self.fail is not None:
            return self.fail(request)
        if str(request.url) == main.STATIONS_INFOS_URL:
            return _to_response(self.infos)
        if str(request.url) == main.STATIONS_STATUS_URL:
            return _to_response(self.status)
        return httpx.Response(404)

    @property
    def infos_calls(self):
        return [call for call in self.calls if call == main.STATIONS_INFOS_URL]

    @property
    def status_calls(self):
        return [call for call in self.calls if call == main.STATIONS_STATUS_URL]


def http_client_override(upstream, timeout=FAKE_TIMEOUT):
    transport = httpx.MockTransport(upstream.handler)

    async def override_get_http_client():
        async with httpx.AsyncClient(transport=transport, timeout=timeout) as client:
            yield client

    return override_get_http_client
