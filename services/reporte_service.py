from typing import Optional

from schemas import ESTADOS_VALIDOS
from repositories.base import ReporteRepository
from services.exceptions import NotFoundError, InvalidStateError


class ReporteService:
    def __init__(self, repo: ReporteRepository):
        self.repo = repo

    def listar(self, estado: Optional[str] = None):
        if estado is not None and estado not in ESTADOS_VALIDOS:
            raise InvalidStateError("Estado invalido")
        return self.repo.list(estado)

    def obtener(self, reporte_id: int):
        r = self.repo.get(reporte_id)
        if r is None:
            raise NotFoundError("El reporte no existe")
        return r

    def crear(self, latitud: float, longitud: float, tipo: str, descripcion: str,
              foto: Optional[bytes] = None, foto_mime: Optional[str] = None):
        return self.repo.create(latitud, longitud, tipo, descripcion, foto, foto_mime)

    def cambiar_estado(self, reporte_id: int, estado: str):
        if estado not in ESTADOS_VALIDOS:
            raise InvalidStateError("Estado invalido")
        r = self.repo.update_estado(reporte_id, estado)
        if r is None:
            raise NotFoundError("El reporte no existe")
        return r

    def eliminar(self, reporte_id: int):
        ok = self.repo.delete(reporte_id)
        if not ok:
            raise NotFoundError("El reporte no existe")