from typing import Optional

from models import Reporte
from repositories.base import ReporteRepository


class FakeReporteRepository(ReporteRepository):
    def __init__(self):
        self._items: list[Reporte] = []
        self._next_id = 1

    def list(self, estado: Optional[str] = None) -> list[Reporte]:
        if estado is None:
            return list(self._items)
        return [r for r in self._items if r.estado == estado]

    def get(self, reporte_id: int) -> Optional[Reporte]:
        for r in self._items:
            if r.id == reporte_id:
                return r
        return None

    def create(self, latitud, longitud, tipo, descripcion, foto=None, foto_mime=None) -> Reporte:
        r = Reporte(
            id=self._next_id,
            latitud=latitud,
            longitud=longitud,
            tipo=tipo,
            descripcion=descripcion,
            estado="reportado",
            foto=foto,
            foto_mime=foto_mime,
        )
        self._next_id += 1
        self._items.append(r)
        return r

    def update_estado(self, reporte_id: int, estado: str) -> Optional[Reporte]:
        r = self.get(reporte_id)
        if r is None:
            return None
        r.estado = estado
        return r

    def delete(self, reporte_id: int) -> bool:
        r = self.get(reporte_id)
        if r is None:
            return False
        self._items.remove(r)
        return True