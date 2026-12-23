import time
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

INFO_STALE = 900
STATION_STALE = 3600


class StationVelib(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    capacity: int
    bikes_available: int
    last_reported: int
    is_renting: bool
    is_returning: bool
    stale: bool = Field(default=True)


# =============


class StationInfos(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: int = Field(alias="station_id")
    name: str = "Nom de station introuvable"
    capacity: int = Field(default=-1, ge=-1)


class StationsInfosData(BaseModel):
    stations: list[StationInfos]


class UpdatedInfos(BaseModel):
    model_config = ConfigDict(extra="ignore")

    data: StationsInfosData
    last_update: int = Field(alias="lastUpdatedOther")
    ttl: int = 3600


# =============


class StationStatus(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: int = Field(alias="station_id")
    bikes_available: int = Field(alias="num_bikes_available")
    last_reported: int
    is_renting: int = 0
    is_returning: int = 0


class StationsStatusData(BaseModel):
    stations: list[StationStatus]


class UpdatedStatus(BaseModel):
    model_config = ConfigDict(extra="ignore")

    data: StationsStatusData
    last_update: int = Field(alias="lastUpdatedOther")
    ttl: int = 3600


class StationsMemory:
    stations_status: list[StationVelib]
    stale: bool
    missing: list[int]
    last_update: int
    fetched_at: float
    ttl: int

    def __init__(self):
        self.last_update = 0
        self.stations_status = []
        self.stale = True
        self.missing = []
        self.fetched_at = 0.0
        self.ttl = 3600

    # ========== Helpers

    @staticmethod
    def ttl_is_over(last_update, ttl, current_time) -> bool:
        """Vérifie si le temps du 'time to live' est terminé ou non"""
        if not last_update:
            return True
        return current_time > last_update + ttl

    def update_stale(self):
        """Vérifie si les données sont 'stale' ou non"""
        current_time = time.time()
        ttl = max(INFO_STALE, self.ttl)
        self.stale = self.ttl_is_over(self.fetched_at, ttl, current_time)
        if self.stations_status:
            for station in self.stations_status:
                station.stale = self.ttl_is_over(
                    station.last_reported, STATION_STALE, current_time
                )

    # ========== Getters

    def is_stale(self) -> bool:
        self.update_stale()
        return self.stale

    def status(self) -> dict[str, Any]:
        return {
            "last_update": self.last_update,
            "stale": self.stale,
            "stations": [s.model_dump(mode="json") for s in self.stations_status],
            "missing": self.missing,
        }

    # ========== Setters

    def set_update_data(self, ttl: int, last_update: int):
        self.ttl = ttl
        self.last_update = last_update

    def update_stations(self, stations: list[StationVelib], id_list: list[int]):
        self.stations_status = stations
        self.check_missing(id_list)
        self.fetched_at = time.time()
        self.update_stale()

    def check_missing(self, id_list: list[int]):
        """Vérifie les stations non identifiées parmi station_id_list."""
        ids = id_list.copy()
        for s in self.stations_status:
            if s.id in ids:
                ids.remove(s.id)
        self.missing = ids


class UpstreamSchemaError(Exception):
    """Réponse amont invalide ou incomplète."""
