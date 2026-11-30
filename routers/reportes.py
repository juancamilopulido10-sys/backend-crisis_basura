import io
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Form, File, UploadFile, Query, status
from fastapi.responses import Response
from sqlalchemy.orm import Session
from pydantic import ValidationError

from database import get_db
from models import Reporte
from schemas import (
    ReporteCreate, ReporteOut, EstadoUpdate, GeoCollection, GeoFeature,
    GeoProperties, iso_z,
)
from auth import get_current_admin
from utils import process_photo

router = APIRouter()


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
def listar_reportes(estado: Optional[str] = Query(None), db: Session = Depends(get_db)):
    q = db.query(Reporte)
    if estado:
        q = q.filter(Reporte.estado == estado)
    rows = q.order_by(Reporte.id).all()
    return GeoCollection(features=[_to_feature(r) for r in rows])


@router.get("/{reporte_id}", response_model=ReporteOut)
def detalle_reporte(reporte_id: int, db: Session = Depends(get_db)):
    r = db.query(Reporte).filter(Reporte.id == reporte_id).first()
    if r is None:
        raise HTTPException(status_code=404, detail="El reporte no existe")
    return _to_out(r)


@router.post("", response_model=ReporteOut, status_code=status.HTTP_201_CREATED)
async def crear_reporte(
    latitud: float = Form(...),
    longitud: float = Form(...),
    tipo: str = Form(...),
    descripcion: str = Form(...),
    foto: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    # Validacion con Pydantic para devolver 422 estilo FastAPI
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

    r = Reporte(
        latitud=data.latitud,
        longitud=data.longitud,
        tipo=data.tipo,
        descripcion=data.descripcion,
        estado="reportado",
        foto=foto_bytes,
        foto_mime=foto_mime,
    )
    db.add(r)
    db.commit()
    db.refresh(r)
    return _to_out(r)


@router.get("/{reporte_id}/foto")
def obtener_foto(reporte_id: int, db: Session = Depends(get_db)):
    r = db.query(Reporte).filter(Reporte.id == reporte_id).first()
    if r is None or r.foto is None:
        raise HTTPException(status_code=404, detail="Foto no encontrada")
    return Response(content=r.foto, media_type=r.foto_mime or "image/jpeg")


@router.patch("/{reporte_id}/estado", response_model=ReporteOut)
def cambiar_estado(
    reporte_id: int,
    body: EstadoUpdate,
    db: Session = Depends(get_db),
    admin: str = Depends(get_current_admin),
):
    r = db.query(Reporte).filter(Reporte.id == reporte_id).first()
    if r is None:
        raise HTTPException(status_code=404, detail="El reporte no existe")
    r.estado = body.estado
    db.commit()
    db.refresh(r)
    return _to_out(r)


@router.delete("/{reporte_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_reporte(
    reporte_id: int,
    db: Session = Depends(get_db),
    admin: str = Depends(get_current_admin),
):
    r = db.query(Reporte).filter(Reporte.id == reporte_id).first()
    if r is None:
        raise HTTPException(status_code=404, detail="El reporte no existe")
    db.delete(r)
    db.commit()
    return None