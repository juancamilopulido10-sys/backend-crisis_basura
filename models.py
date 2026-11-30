from sqlalchemy import Column, Integer, Float, String, Text, LargeBinary, DateTime
from sqlalchemy.sql import func
from database import Base


class Reporte(Base):
    __tablename__ = "reportes"

    id = Column(Integer, primary_key=True, index=True)
    latitud = Column(Float, nullable=False)
    longitud = Column(Float, nullable=False)
    tipo = Column(String(20), nullable=False)
    descripcion = Column(Text, nullable=False)
    estado = Column(String(20), nullable=False, default="reportado")
    foto = Column(LargeBinary, nullable=True)
    foto_mime = Column(String(50), nullable=True)
    creado_en = Column(DateTime, nullable=False, default=func.now())
    actualizado_en = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now())


class Admin(Base):
    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, index=True)
    usuario = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)