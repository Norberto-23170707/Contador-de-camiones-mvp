from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import relationship

from app.database import Base


class Cliente(Base):
    __tablename__ = "clientes"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(255), nullable=False)
    plan = Column(String(100), nullable=False, default="basico")
    fecha_alta = Column(Date, nullable=False, server_default=func.current_date())

    camiones = relationship("Camion", back_populates="cliente")


class Camion(Base):
    __tablename__ = "camiones"

    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id", ondelete="CASCADE"), nullable=False)
    nombre = Column(String(255), nullable=False)
    placa = Column(String(20), nullable=False)
    ruta_asignada = Column(String(255), nullable=True)
    api_key = Column(String(64), nullable=False, unique=True, index=True)
    activo = Column(Boolean, nullable=False, default=True)
    fecha_alta = Column(Date, nullable=False, server_default=func.current_date())

    cliente = relationship("Cliente", back_populates="camiones")
    eventos = relationship("EventoConteo", back_populates="camion", cascade="all, delete-orphan")


class EventoConteo(Base):
    __tablename__ = "eventos_conteo"
    __table_args__ = (
        UniqueConstraint("evento_uid", name="uq_eventos_conteo_evento_uid"),
        Index("ix_eventos_conteo_camion_timestamp", "camion_id", "timestamp"),
        Index("ix_eventos_conteo_timestamp", "timestamp"),
    )

    id = Column(Integer, primary_key=True, index=True)
    camion_id = Column(Integer, ForeignKey("camiones.id", ondelete="CASCADE"), nullable=False)
    evento_uid = Column(String(64), nullable=False)
    timestamp = Column(DateTime(timezone=True), nullable=False)
    evento = Column(String(10), nullable=False)
    track_id = Column(Integer, nullable=False)
    total_subieron = Column(Integer, nullable=False, default=0)
    total_bajaron = Column(Integer, nullable=False, default=0)
    dentro = Column(Integer, nullable=False, default=0)
    recibido_en = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    camion = relationship("Camion", back_populates="eventos")
