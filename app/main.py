import asyncio
import os
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Annotated, Any

import httpx
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ValidationError

from .classes import (
    StationInfos,
    StationsMemory,
    StationStatus,
    StationVelib,
    UpdatedInfos,
    UpdatedStatus,
    UpstreamSchemaError,
)

load_dotenv(Path(__file__).with_name(".env"))


app = FastAPI()

VERSION = os.environ.get("VERSION")
STATIONS_STATUS_URL = (
    "https://velib-metropole-opendata.smovengo.cloud/"
    "opendata/Velib_Metropole/station_status.json"
)
STATIONS_INFOS_URL = (
    "https://velib-metropole-opendata.smovengo.cloud/"
    "opendata/Velib_Metropole/station_information.json"
)
WATCHED_STATIONS = [82550543, 237624030, 54000610]
REQUEST_TIMEOUT = 3

memory = StationsMemory()

refresh_lock = asyncio.Lock()


def validate_by_type[ModelT: BaseModel](
    model_cls: type[ModelT], value: object
) -> ModelT:
    try:
        return model_cls.model_validate(value)
    except ValidationError as exc:
        raise UpstreamSchemaError(
            f"Invalid schema ({model_cls.__name__})"
        ) from exc


async def get_http_client() -> AsyncIterator[httpx.AsyncClient]:
    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
        yield client


async def fetch_data(
    url: str, client: httpx.AsyncClient, timeout: int = REQUEST_TIMEOUT
) -> dict[str, Any]:
    """Récupère le JSON d'une API via l'argument url."""
    resp = await client.get(url, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    return data


async def fetch_stations_infos(client: httpx.AsyncClient) -> dict[int, StationInfos]:
    """Orchestre la récupération et le tri du nom des stations."""
    raw_resp = await fetch_data(STATIONS_INFOS_URL, client)
    valid_resp = validate_by_type(UpdatedInfos, raw_resp)
    stations_infos: dict[int, StationInfos] = {}
    for station in valid_resp.data.stations:
        if station.id in WATCHED_STATIONS:
            stations_infos[station.id] = station
    return stations_infos


async def fetch_stations_status(
    client: httpx.AsyncClient,
) -> tuple[dict[int, StationStatus], UpdatedStatus]:
    """Orchestre la récupération et le tri du statut des stations."""
    raw_resp = await fetch_data(STATIONS_STATUS_URL, client)
    valid_resp = validate_by_type(UpdatedStatus, raw_resp)
    stations_status: dict[int, StationStatus] = {}
    for station in valid_resp.data.stations:
        if station.id in WATCHED_STATIONS:
            stations_status[station.id] = station
    return stations_status, valid_resp


def merge_infos_status(s_infos, s_status) -> list[StationVelib]:
    stations: list[StationVelib] = []
    for station_id in WATCHED_STATIONS:
        if not s_infos.get(station_id) or not s_status.get(station_id):
            continue
        merged = s_infos[station_id].model_dump() | s_status[station_id].model_dump()
        station = validate_by_type(StationVelib, merged)
        stations.append(station)
    return stations


async def get_status(client: httpx.AsyncClient) -> dict[str, Any]:
    """Orchestre la récupération et du nettoyage des stations."""
    if not memory.is_stale():
        return memory.status()
    async with refresh_lock:
        if memory.is_stale():
            stations_infos = await fetch_stations_infos(client)
            stations_status, status_response = await fetch_stations_status(client)
            stations_full = merge_infos_status(stations_infos, stations_status)
            memory.set_update_data(status_response.ttl, status_response.last_update)
            memory.update_stations(stations_full, WATCHED_STATIONS)
        return memory.status()


async def get_all_stations(client: httpx.AsyncClient) -> dict[str, Any]:
    """Récupération des stations et traduction des erreurs en 503."""
    try:
        return await get_status(client)
    except UpstreamSchemaError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e),
        )
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Upstream timeout",
        )
    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Upstream HTTP {e.response.status_code}",
        )
    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Upstream unreachable",
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Upstream invalid JSON",
        )


@app.get("/version")
def version():
    return {"version": VERSION}


@app.get("/healthz")
def get_health():
    return {"status": "ok"}


@app.get("/availability")
async def get_availability(
    client: Annotated[httpx.AsyncClient, Depends(get_http_client)],
):

    payload = await get_all_stations(client)

    if payload.get("missing"):
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=payload,
        )
    return payload
