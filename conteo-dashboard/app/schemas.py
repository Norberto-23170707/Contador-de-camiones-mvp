from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class EventoConteoCreate(BaseModel):
    evento_uid: str = Field(..., min_length=1, max_length=64)
    timestamp: datetime
    evento: Literal["subio", "bajo"]
    track_id: int
    total_subieron: int = Field(..., ge=0)
    total_bajaron: int = Field(..., ge=0)
    dentro: int = Field(..., ge=0)


class EventoConteoResponse(BaseModel):
    status: str
    evento_id: Optional[int] = None


class ResumenHora(BaseModel):
    hora: int
    subieron: int
    bajaron: int


class ResumenResponse(BaseModel):
    camiones_activos: int
    pasajeros_hoy: int
    subidas_hoy: int
    bajadas_hoy: int
    ocupacion_total: int
    por_hora: list[ResumenHora]


class SerieHora(BaseModel):
    hora: int
    subieron: int
    bajaron: int
    dentro_max: int


class SerieResponse(BaseModel):
    camion_id: int
    por_hora: list[SerieHora]
