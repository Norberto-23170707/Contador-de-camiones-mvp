from datetime import date, datetime
from typing import Optional
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.crud import (
    detalle_camion_dia,
    listar_camiones_con_estado,
    reporte_rango,
    resumen_dia,
)
from app.database import get_db
from app.models import Camion

router = APIRouter(tags=["dashboard"])
templates = Jinja2Templates(directory="app/templates")
MX_TZ = ZoneInfo("America/Mexico_City")


def _hoy() -> date:
    return datetime.now(MX_TZ).date()


@router.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    resumen = resumen_dia(db, _hoy())
    return templates.TemplateResponse(
        request,
        "index.html",
        {"resumen": resumen, "fecha": _hoy()},
    )


@router.get("/camiones", response_class=HTMLResponse)
def camiones_lista(request: Request, db: Session = Depends(get_db)):
    items = listar_camiones_con_estado(db)
    return templates.TemplateResponse(
        request,
        "camiones.html",
        {"camiones": items},
    )


@router.get("/camiones/{camion_id}", response_class=HTMLResponse)
def camion_detalle(request: Request, camion_id: int, db: Session = Depends(get_db)):
    detalle = detalle_camion_dia(db, camion_id, _hoy())
    if not detalle:
        raise HTTPException(status_code=404, detail="Camión no encontrado")

    return templates.TemplateResponse(
        request,
        "camion_detalle.html",
        {"detalle": detalle, "fecha": _hoy()},
    )


@router.get("/reportes", response_class=HTMLResponse)
def reportes(
    request: Request,
    db: Session = Depends(get_db),
    fecha_inicio: Optional[date] = Query(None, alias="fecha_inicio"),
    fecha_final: Optional[date] = Query(None, alias="fecha_final"),
    camion_id: Optional[int] = Query(None),
):
    hoy = _hoy()
    if fecha_inicio is None:
        fecha_inicio = hoy
    if fecha_final is None:
        fecha_final = hoy

    camiones = db.query(Camion).order_by(Camion.nombre).all()
    filas = reporte_rango(db, fecha_inicio, fecha_final, camion_id)

    return templates.TemplateResponse(
        request,
        "reportes.html",
        {
            "filas": filas,
            "camiones": camiones,
            "fecha_inicio": fecha_inicio,
            "fecha_final": fecha_final,
            "camion_id": camion_id,
        },
    )
