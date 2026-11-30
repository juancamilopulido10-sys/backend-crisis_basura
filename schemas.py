from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator

TIPOS_VALIDOS = {"basura", "escombros", "llantas", "otro"}
ESTADOS_VALIDOS = {"reportado", "en_atencion", "limpiado"}


def iso_z(dt: Optional[datetime]) -> Optional[str]:
    if dt is None:
        return None
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


class ReporteCreate(BaseModel):
    latitud: float
    longitud: float
    tipo: str
    descripcion: str

    @field_validator("latitud")
    @classmethod
    def v_lat(cls, v):
        if v < -90 or v > 90:
            raise ValueError("Debe ser un numero entre -90 y 90")
        return v

    @field_validator("longitud")
    @classmethod
    def v_lng(cls, v):
        if v < -180 or v > 180:
            raise ValueError("Debe ser un numero entre -180 y 180")
        return v

    @field_validator("tipo")
    @classmethod
    def v_tipo(cls, v):
        if v not in TIPOS_VALIDOS:
            raise ValueError("Debe ser uno de: basura, escombros, llantas, otro")
        return v

    @field_validator("descripcion")
    @classmethod
    def v_desc(cls, v):
        v = v.strip()
        if len(v) < 1 or len(v) > 300:
            raise ValueError("Debe tener entre 1 y 300 caracteres")
        return v


class EstadoUpdate(BaseModel):
    estado: str

    @field_validator("estado")
    @classmethod
    def v_estado(cls, v):
        if v not in ESTADOS_VALIDOS:
            raise ValueError("Debe ser uno de: reportado, en_atencion, limpiado")
        return v


class LoginIn(BaseModel):
    usuario: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ReporteOut(BaseModel):
    id: int
    latitud: float
    longitud: float
    tipo: str
    descripcion: str
    estado: str
    foto_url: Optional[str] = None
    creado_en: str
    actualizado_en: str


class GeoProperties(BaseModel):
    id: int
    tipo: str
    descripcion: str
    estado: str
    tiene_foto: bool
    creado_en: str


class GeoFeature(BaseModel):
    type: str = "Feature"
    geometry: dict
    properties: GeoProperties


class GeoCollection(BaseModel):
    type: str = "FeatureCollection"
    features: List[GeoFeature]