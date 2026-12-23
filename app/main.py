import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated, Any

import httpx
from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ValidationError

from .classes import (
    Settings,
    StationInfos,
    StationsMemory,
    StationStatus,
    StationVelib,
    UpdatedInfos,
    UpdatedStatus,
    UpstreamSchemaError,
)

STATIONS_STATUS_URL = (
    "https://velib-metropole-opendata.smovengo.cloud/"
    "opendata/Velib_Metropole/station_status.json"
)
STATIONS_INFOS_URL = (
    "https://velib-metropole-opendata.smovengo.cloud/"
    "opendata/Velib_Metropole/station_information.json"
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = Settings()

    app.state.settings = settings
    app.state.memory = StationsMemory()
    app.state.refresh_lock = asyncio.Lock()
    app.state.logger = logging.getLogger(__name__)

    if settings.velib_stations == []:
        raise RuntimeError("env var missing -> `VELIB_STATIONS=[<int>]`.")
    if settings.version == "":
        raise RuntimeError("env var missing -> `VERSION='<str>'`.")
    if settings.timeout == -1:
        settings.timeout = 3
        app.state.logger.warning(
            "WARN: env var missing -> 'TIMEOUT=<int>'.\nFallback on '3 seconds' default value."
        )

    client = httpx.AsyncClient(timeout=settings.timeout)
    app.state.http_client = client
    try:
        yield
    finally:
        await client.aclose()


app = FastAPI(lifespan=lifespan)


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_http_client(request: Request) -> httpx.AsyncClient:
    return request.app.state.http_client


def get_memory(request: Request) -> StationsMemory:
    return request.app.state.memory


def get_refresh_lock(request: Request) -> asyncio.Lock:
    return request.app.state.refresh_lock


def validate_by_type[ModelT: BaseModel](
    model_cls: type[ModelT], value: object
) -> ModelT:
    try:
        return model_cls.model_validate(value)
    except ValidationError as exc:
        raise UpstreamSchemaError(f"Invalid schema ({model_cls.__name__})") from exc


async def fetch_data(url: str, client: httpx.AsyncClient) -> dict[str, Any]:
    resp = await client.get(url)
    resp.raise_for_status()
    return resp.json()


async def fetch_stations_infos(
    client: httpx.AsyncClient,
    velib_stations: list[int],
) -> tuple[dict[int, StationInfos], UpdatedInfos]:
    raw_resp = await fetch_data(STATIONS_INFOS_URL, client)
    valid_resp = validate_by_type(UpdatedInfos, raw_resp)
    watched = set(velib_stations)
    stations_infos = {
        station.id: station
        for station in valid_resp.data.stations
        if station.id in watched
    }
    return stations_infos, valid_resp


async def fetch_stations_status(
    client: httpx.AsyncClient,
    velib_stations: list[int],
) -> tuple[dict[int, StationStatus], UpdatedStatus]:
    raw_resp = await fetch_data(STATIONS_STATUS_URL, client)
    valid_resp = validate_by_type(UpdatedStatus, raw_resp)
    watched = set(velib_stations)
    stations_status = {
        station.id: station
        for station in valid_resp.data.stations
        if station.id in watched
    }
    return stations_status, valid_resp


def merge_infos_status(
    s_infos: dict[int, StationInfos],
    s_status: dict[int, StationStatus],
    velib_stations: list[int],
) -> list[StationVelib]:
    stations: list[StationVelib] = []
    for station_id in velib_stations:
        info = s_infos.get(station_id)
        st = s_status.get(station_id)
        if not info or not st:
            continue
        merged = info.model_dump() | st.model_dump()
        stations.append(validate_by_type(StationVelib, merged))
    return stations


async def get_status(
    client: httpx.AsyncClient,
    memory: StationsMemory,
    refresh_lock: asyncio.Lock,
    settings: Settings,
) -> dict[str, Any]:
    if not memory.is_stale():
        return memory.status()

    async with refresh_lock:
        if memory.is_stale():
            infos_stale = memory.is_infos_stale()
            if infos_stale:
                stations_infos, infos_response = await fetch_stations_infos(
                    client, settings.velib_stations
                )
                memory.set_update_infos(infos_response.last_update, stations_infos)
            else:
                stations_infos = memory.get_stations_infos()
            stations_status, status_response = await fetch_stations_status(
                client, settings.velib_stations
            )
            stations_full = merge_infos_status(
                stations_infos, stations_status, settings.velib_stations
            )
            memory.set_update_data(status_response.ttl, status_response.last_update)
            memory.update_stations(stations_full, settings.velib_stations)
        return memory.status()


async def get_all_stations(
    client: httpx.AsyncClient,
    memory: StationsMemory,
    refresh_lock: asyncio.Lock,
    settings: Settings,
) -> dict[str, Any]:
    try:
        return await get_status(client, memory, refresh_lock, settings)
    except UpstreamSchemaError as e:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(e)) from e
    except httpx.TimeoutException as e:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE, detail="Upstream timeout"
        ) from e
    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Upstream HTTP {e.response.status_code}",
        ) from e
    except httpx.RequestError as e:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE, detail="Upstream unreachable"
        ) from e
    except ValueError as e:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE, detail="Upstream invalid JSON"
        ) from e


@app.get("/version")
def version(settings: Annotated[Settings, Depends(get_settings)]):
    return {"version": settings.version}


@app.get("/healthz")
def get_health():
    return {"status": "ok"}


@app.get("/availability")
async def get_availability(
    client: Annotated[httpx.AsyncClient, Depends(get_http_client)],
    memory: Annotated[StationsMemory, Depends(get_memory)],
    refresh_lock: Annotated[asyncio.Lock, Depends(get_refresh_lock)],
    settings: Annotated[Settings, Depends(get_settings)],
):
    payload = await get_all_stations(client, memory, refresh_lock, settings)
    if payload.get("missing"):
        return JSONResponse(status_code=status.HTTP_202_ACCEPTED, content=payload)
    return payload
