from datetime import datetime
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_camion_por_api_key
from app.crud import (
    crear_evento,
    get_evento_por_uid,
    resumen_dia,
    serie_camion_dia,
)
from app.database import get_db
from app.models import Camion
from app.schemas import EventoConteoCreate, EventoConteoResponse, ResumenResponse, SerieResponse

router = APIRouter(prefix="/api", tags=["api"])
MX_TZ = ZoneInfo("America/Mexico_City")


@router.post("/conteo", response_model=EventoConteoResponse)
def recibir_conteo(
    payload: EventoConteoCreate,
    db: Session = Depends(get_db),
    camion: Camion = Depends(get_camion_por_api_key),
):
    existente = get_evento_por_uid(db, payload.evento_uid)
    if existente:
        return EventoConteoResponse(status="duplicado_ignorado")

    evento = crear_evento(db, camion, payload)
    return EventoConteoResponse(status="ok", evento_id=evento.id)


@router.get("/resumen", response_model=ResumenResponse)
def api_resumen(db: Session = Depends(get_db)):
    hoy = datetime.now(MX_TZ).date()
    data = resumen_dia(db, hoy)
    return ResumenResponse(**data)


@router.get("/camiones/{camion_id}/serie", response_model=SerieResponse)
def api_serie_camion(camion_id: int, db: Session = Depends(get_db)):
    camion = db.query(Camion).filter(Camion.id == camion_id).first()
    if not camion:
        raise HTTPException(status_code=404, detail="Camión no encontrado")

    hoy = datetime.now(MX_TZ).date()
    serie = serie_camion_dia(db, camion_id, hoy)
    if serie is None:
        raise HTTPException(status_code=404, detail="Camión no encontrado")

    return SerieResponse(camion_id=camion_id, por_hora=serie)
