from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Form, File, UploadFile, Query, status
from fastapi.responses import Response
from sqlalchemy.orm import Session
from pydantic import ValidationError

from database import get_db
from models import Reporte
from schemas import (
    ReporteCreate, ReporteOut, EstadoUpdate, GeoCollection, GeoFeature,
    GeoProperties, iso_z, ESTADOS_VALIDOS,
)
from repositories.sqlalchemy_repo import SqlAlchemyReporteRepository
from services.reporte_service import ReporteService
from services.exceptions import NotFoundError, InvalidStateError
from auth import get_current_admin
from utils import process_photo


router = APIRouter()


def get_service(db: Session = Depends(get_db)) -> ReporteService:
    repo = SqlAlchemyReporteRepository(db)
    return ReporteService(repo)


def _to_out(r: Reporte) -> ReporteOut:
    foto_url = f"/api/v1/reportes/{r.id}/foto" if r.foto is not None else None
    return ReporteOut(
        id=r.id,
        latitud=r.latitud,
        longitud=r.longitud,
        tipo=r.tipo,
        descripcion=r.descripcion,
        estado=r.estado,
        foto_url=foto_url,
        creado_en=iso_z(r.creado_en),
        actualizado_en=iso_z(r.actualizado_en),
    )


def _to_feature(r: Reporte) -> GeoFeature:
    return GeoFeature(
        type="Feature",
        geometry={"type": "Point", "coordinates": [r.longitud, r.latitud]},
        properties=GeoProperties(
            id=r.id,
            tipo=r.tipo,
            descripcion=r.descripcion,
            estado=r.estado,
            tiene_foto=r.foto is not None,
            creado_en=iso_z(r.creado_en),
        ),
    )


@router.get("", response_model=GeoCollection)
def listar_reportes(
    estado: Optional[str] = Query(None),
    service: ReporteService = Depends(get_service),
):
    try:
        rows = service.listar(estado)
    except InvalidStateError:
        raise HTTPException(status_code=422, detail=[{"loc": ["query", "estado"], "msg": "Estado invalido", "type": "value_error"}])
    return GeoCollection(features=[_to_feature(r) for r in rows])


@router.get("/{reporte_id}", response_model=ReporteOut)
def detalle_reporte(reporte_id: int, service: ReporteService = Depends(get_service)):
    try:
        r = service.obtener(reporte_id)
    except NotFoundError:
        raise HTTPException(status_code=404, detail="El reporte no existe")
    return _to_out(r)


@router.post("", response_model=ReporteOut, status_code=status.HTTP_201_CREATED)
async def crear_reporte(
    latitud: float = Form(...),
    longitud: float = Form(...),
    tipo: str = Form(...),
    descripcion: str = Form(...),
    foto: Optional[UploadFile] = File(None),
    service: ReporteService = Depends(get_service),
):
    try:
        data = ReporteCreate(
            latitud=latitud,
            longitud=longitud,
            tipo=tipo,
            descripcion=descripcion,
        )
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=[
            {"loc": list(err.get("loc", [])), "msg": err.get("msg", ""), "type": err.get("type", "")}
            for err in e.errors()
        ])

    foto_bytes = None
    foto_mime = None
    if foto is not None and foto.filename:
        raw = await foto.read()
        try:
            foto_bytes, foto_mime = process_photo(raw, foto.content_type or "")
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

    r = service.crear(data.latitud, data.longitud, data.tipo, data.descripcion, foto_bytes, foto_mime)
    return _to_out(r)


@router.get("/{reporte_id}/foto")
def obtener_foto(reporte_id: int, service: ReporteService = Depends(get_service)):
    try:
        r = service.obtener(reporte_id)
    except NotFoundError:
        raise HTTPException(status_code=404, detail="El reporte no existe")
    if r.foto is None:
        raise HTTPException(status_code=404, detail="Foto no encontrada")
    return Response(content=r.foto, media_type=r.foto_mime or "image/jpeg")


@router.patch("/{reporte_id}/estado", response_model=ReporteOut)
def cambiar_estado(
    reporte_id: int,
    body: EstadoUpdate,
    service: ReporteService = Depends(get_service),
    admin: str = Depends(get_current_admin),
):
    try:
        r = service.cambiar_estado(reporte_id, body.estado)
    except InvalidStateError:
        raise HTTPException(status_code=422, detail="Estado invalido")
    except NotFoundError:
        raise HTTPException(status_code=404, detail="El reporte no existe")
    return _to_out(r)


@router.delete("/{reporte_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_reporte(
    reporte_id: int,
    service: ReporteService = Depends(get_service),
    admin: str = Depends(get_current_admin),
):
    try:
        service.eliminar(reporte_id)
    except NotFoundError:
        raise HTTPException(status_code=404, detail="El reporte no existe")
    return None