from datetime import date, datetime, time, timezone
from typing import Optional
from zoneinfo import ZoneInfo

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import Camion, EventoConteo, Cliente
from app.schemas import EventoConteoCreate

MX_TZ = ZoneInfo("America/Mexico_City")


def _inicio_dia(dt: date) -> datetime:
    return datetime.combine(dt, time.min, tzinfo=MX_TZ)


def _fin_dia(dt: date) -> datetime:
    return datetime.combine(dt, time.max, tzinfo=MX_TZ)


def get_evento_por_uid(db: Session, evento_uid: str) -> Optional[EventoConteo]:
    return db.query(EventoConteo).filter(EventoConteo.evento_uid == evento_uid).first()


def crear_evento(db: Session, camion: Camion, payload: EventoConteoCreate) -> EventoConteo:
    ts = payload.timestamp
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=MX_TZ)
    else:
        ts = ts.astimezone(MX_TZ)

    evento = EventoConteo(
        camion_id=camion.id,
        evento_uid=payload.evento_uid,
        timestamp=ts,
        evento=payload.evento,
        track_id=payload.track_id,
        total_subieron=payload.total_subieron,
        total_bajaron=payload.total_bajaron,
        dentro=payload.dentro,
    )
    db.add(evento)
    db.commit()
    db.refresh(evento)
    return evento


def contar_camiones_activos(db: Session) -> int:
    return db.query(Camion).filter(Camion.activo.is_(True)).count()


def _eventos_en_rango(
    db: Session,
    inicio: datetime,
    fin: datetime,
    camion_id: Optional[int] = None,
):
    q = db.query(EventoConteo).filter(
        EventoConteo.timestamp >= inicio,
        EventoConteo.timestamp <= fin,
    )
    if camion_id is not None:
        q = q.filter(EventoConteo.camion_id == camion_id)
    return q


def resumen_dia(db: Session, dia: date) -> dict:
    inicio = _inicio_dia(dia)
    fin = _fin_dia(dia)
    eventos = _eventos_en_rango(db, inicio, fin).all()

    subidas = sum(1 for e in eventos if e.evento == "subio")
    bajadas = sum(1 for e in eventos if e.evento == "bajo")

    ocupacion_por_camion: dict[int, int] = {}
    subieron_por_camion: dict[int, int] = {}
    for e in sorted(eventos, key=lambda x: x.timestamp):
        ocupacion_por_camion[e.camion_id] = e.dentro
        subieron_por_camion[e.camion_id] = e.total_subieron

    por_hora: dict[int, dict] = {}
    for e in eventos:
        hora = e.timestamp.astimezone(MX_TZ).hour
        if hora not in por_hora:
            por_hora[hora] = {"subieron": 0, "bajaron": 0}
        if e.evento == "subio":
            por_hora[hora]["subieron"] += 1
        elif e.evento == "bajo":
            por_hora[hora]["bajaron"] += 1

    serie = [
        {"hora": h, "subieron": por_hora[h]["subieron"], "bajaron": por_hora[h]["bajaron"]}
        for h in sorted(por_hora.keys())
    ]

    return {
        "camiones_activos": contar_camiones_activos(db),
        "pasajeros_hoy": sum(subieron_por_camion.values()),
        "subidas_hoy": subidas,
        "bajadas_hoy": bajadas,
        "ocupacion_total": sum(ocupacion_por_camion.values()),
        "por_hora": serie,
    }


def listar_camiones_con_estado(db: Session) -> list[dict]:
    camiones = db.query(Camion).order_by(Camion.nombre).all()
    hoy = datetime.now(MX_TZ).date()
    inicio = _inicio_dia(hoy)
    fin = _fin_dia(hoy)
    resultado = []

    for camion in camiones:
        ultimo = (
            db.query(EventoConteo)
            .filter(EventoConteo.camion_id == camion.id)
            .order_by(EventoConteo.timestamp.desc())
            .first()
        )
        eventos_hoy = (
            db.query(EventoConteo)
            .filter(
                EventoConteo.camion_id == camion.id,
                EventoConteo.timestamp >= inicio,
                EventoConteo.timestamp <= fin,
            )
            .order_by(EventoConteo.timestamp.asc())
            .all()
        )
        ocupacion = ultimo.dentro if ultimo else 0
        if eventos_hoy:
            ocupacion = eventos_hoy[-1].dentro

        resultado.append(
            {
                "camion": camion,
                "ultima_conexion": ultimo.timestamp if ultimo else None,
                "ocupacion_actual": ocupacion,
            }
        )
    return resultado


def detalle_camion_dia(db: Session, camion_id: int, dia: date) -> Optional[dict]:
    camion = db.query(Camion).filter(Camion.id == camion_id).first()
    if not camion:
        return None

    inicio = _inicio_dia(dia)
    fin = _fin_dia(dia)
    eventos = (
        db.query(EventoConteo)
        .filter(
            EventoConteo.camion_id == camion_id,
            EventoConteo.timestamp >= inicio,
            EventoConteo.timestamp <= fin,
        )
        .order_by(EventoConteo.timestamp.asc())
        .all()
    )

    subidas = sum(1 for e in eventos if e.evento == "subio")
    bajadas = sum(1 for e in eventos if e.evento == "bajo")
    ocupacion = eventos[-1].dentro if eventos else 0

    por_hora: dict[int, dict] = {}
    for e in eventos:
        hora = e.timestamp.astimezone(MX_TZ).hour
        if hora not in por_hora:
            por_hora[hora] = {"subieron": 0, "bajaron": 0, "dentro_max": 0}
        if e.evento == "subio":
            por_hora[hora]["subieron"] += 1
        elif e.evento == "bajo":
            por_hora[hora]["bajaron"] += 1
        por_hora[hora]["dentro_max"] = max(por_hora[hora]["dentro_max"], e.dentro)

    serie = [
        {
            "hora": h,
            "subieron": por_hora[h]["subieron"],
            "bajaron": por_hora[h]["bajaron"],
            "dentro_max": por_hora[h]["dentro_max"],
        }
        for h in sorted(por_hora.keys())
    ]

    recientes = (
        db.query(EventoConteo)
        .filter(EventoConteo.camion_id == camion_id)
        .order_by(EventoConteo.timestamp.desc())
        .limit(50)
        .all()
    )

    return {
        "camion": camion,
        "subidas_dia": subidas,
        "bajadas_dia": bajadas,
        "ocupacion_actual": ocupacion,
        "por_hora": serie,
        "eventos_recientes": recientes,
    }


def serie_camion_dia(db: Session, camion_id: int, dia: date) -> Optional[list[dict]]:
    detalle = detalle_camion_dia(db, camion_id, dia)
    if detalle is None:
        return None
    return detalle["por_hora"]


def reporte_rango(
    db: Session,
    fecha_inicio: date,
    fecha_fin: date,
    camion_id: Optional[int] = None,
) -> list[dict]:
    camiones_q = db.query(Camion)
    if camion_id is not None:
        camiones_q = camiones_q.filter(Camion.id == camion_id)
    camiones = camiones_q.order_by(Camion.nombre).all()

    inicio = _inicio_dia(fecha_inicio)
    fin = _fin_dia(fecha_fin)
    filas = []

    for camion in camiones:
        eventos = (
            db.query(EventoConteo)
            .filter(
                EventoConteo.camion_id == camion.id,
                EventoConteo.timestamp >= inicio,
                EventoConteo.timestamp <= fin,
            )
            .order_by(EventoConteo.timestamp.asc())
            .all()
        )
        if not eventos:
            continue

        subidas = sum(1 for e in eventos if e.evento == "subio")
        bajadas = sum(1 for e in eventos if e.evento == "bajo")
        ocupacion_max = max(e.dentro for e in eventos)
        ultimo = eventos[-1]

        filas.append(
            {
                "camion": camion.nombre,
                "placa": camion.placa,
                "ruta": camion.ruta_asignada or "—",
                "subidas": subidas,
                "bajadas": bajadas,
                "ocupacion_maxima": ocupacion_max,
                "ultimo_dato": ultimo.timestamp,
            }
        )
    return filas


def seed_datos(db: Session) -> None:
    if db.query(Cliente).first():
        return

    cliente = Cliente(nombre="Transportes Demo SA de CV", plan="profesional")
    db.add(cliente)
    db.flush()

    camion = Camion(
        cliente_id=cliente.id,
        nombre="Camión 01",
        placa="ABC-1234",
        ruta_asignada="Centro - Norte",
        api_key="demo-api-key-camion-01",
        activo=True,
    )
    db.add(camion)
    db.commit()
