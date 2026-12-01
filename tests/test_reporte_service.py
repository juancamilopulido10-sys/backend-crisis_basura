import pytest

from services.reporte_service import ReporteService
from services.exceptions import NotFoundError, InvalidStateError
from tests.fake_repo import FakeReporteRepository


@pytest.fixture
def service():
    return ReporteService(FakeReporteRepository())


def test_crear_reporte(service):
    r = service.crear(4.6, -74.0, "basura", "desc")
    assert r.id == 1
    assert r.estado == "reportado"
    assert r.tipo == "basura"


def test_listar(service):
    service.crear(4.6, -74.0, "basura", "a")
    service.crear(4.7, -74.1, "escombros", "b")
    assert len(service.listar()) == 2


def test_cambiar_estado(service):
    r = service.crear(4.6, -74.0, "basura", "desc")
    actualizado = service.cambiar_estado(r.id, "limpiado")
    assert actualizado.estado == "limpiado"


def test_eliminar(service):
    r = service.crear(4.6, -74.0, "basura", "desc")
    service.eliminar(r.id)
    assert service.listar() == []


def test_reporte_no_existe_obtener(service):
    with pytest.raises(NotFoundError):
        service.obtener(999)


def test_reporte_no_existe_cambiar_estado(service):
    with pytest.raises(NotFoundError):
        service.cambiar_estado(999, "limpiado")


def test_reporte_no_existe_eliminar(service):
    with pytest.raises(NotFoundError):
        service.eliminar(999)


def test_estado_invalido(service):
    r = service.crear(4.6, -74.0, "basura", "desc")
    with pytest.raises(InvalidStateError):
        service.cambiar_estado(r.id, "desconocido")


def test_filtro_estado_invalido(service):
    with pytest.raises(InvalidStateError):
        service.listar("nope")