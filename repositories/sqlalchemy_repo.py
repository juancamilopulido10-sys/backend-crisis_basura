from typing import Optional

from sqlalchemy.orm import Session

from models import Reporte
from repositories.base import ReporteRepository


class SqlAlchemyReporteRepository(ReporteRepository):
    def __init__(self, db: Session):
        self.db = db

    def list(self, estado: Optional[str] = None) -> list[Reporte]:
        q = self.db.query(Reporte)
        if estado is not None:
            q = q.filter(Reporte.estado == estado)
        return q.order_by(Reporte.id).all()

    def get(self, reporte_id: int) -> Optional[Reporte]:
        return self.db.query(Reporte).filter(Reporte.id == reporte_id).first()

    def create(self, latitud, longitud, tipo, descripcion, foto=None, foto_mime=None) -> Reporte:
        r = Reporte(
            latitud=latitud,
            longitud=longitud,
            tipo=tipo,
            descripcion=descripcion,
            estado="reportado",
            foto=foto,
            foto_mime=foto_mime,
        )
        self.db.add(r)
        self.db.commit()
        self.db.refresh(r)
        return r

    def update_estado(self, reporte_id: int, estado: str) -> Optional[Reporte]:
        r = self.get(reporte_id)
        if r is None:
            return None
        r.estado = estado
        self.db.commit()
        self.db.refresh(r)
        return r

    def delete(self, reporte_id: int) -> bool:
        r = self.get(reporte_id)
        if r is None:
            return False
        self.db.delete(r)
        self.db.commit()
        return True