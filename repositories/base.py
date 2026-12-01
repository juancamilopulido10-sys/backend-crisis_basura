from abc import ABC, abstractmethod
from typing import List, Optional

from models import Reporte


class ReporteRepository(ABC):
    """Interfaz (abstraccion) para el acceso a datos de Reporte."""

    @abstractmethod
    def list(self, estado: Optional[str] = None) -> List[Reporte]:
        ...

    @abstractmethod
    def get(self, reporte_id: int) -> Optional[Reporte]:
        ...

    @abstractmethod
    def create(self, latitud: float, longitud: float, tipo: str, descripcion: str,
               foto: Optional[bytes] = None, foto_mime: Optional[str] = None) -> Reporte:
        ...

    @abstractmethod
    def update_estado(self, reporte_id: int, estado: str) -> Optional[Reporte]:
        ...

    @abstractmethod
    def delete(self, reporte_id: int) -> bool:
        ...