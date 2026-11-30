import os
from datetime import datetime
from database import SessionLocal
from models import Reporte, Admin
from auth import hash_password
from config import ADMIN_USER, ADMIN_PASSWORD

MOCK_REPORTES = [
    {"coordinates": [-74.0817, 4.6097], "tipo": "escombros", "descripcion": "Escombros en el anden frente al parque", "estado": "reportado", "creado_en": "2026-11-24T20:30:00Z"},
    {"coordinates": [-74.05, 4.62], "tipo": "basura", "descripcion": "Basura en la calle 50 cerca de la tienda", "estado": "en_atencion", "creado_en": "2026-11-24T21:00:00Z"},
    {"coordinates": [-74.09, 4.58], "tipo": "llantas", "descripcion": "Llantas abandonadas en el barrio", "estado": "limpiado", "creado_en": "2026-11-24T21:30:00Z"},
    {"coordinates": [-74.07, 4.61], "tipo": "otro", "descripcion": "Residuos electronicos en el contenedor", "estado": "reportado", "creado_en": "2026-11-24T22:00:00Z"},
    {"coordinates": [-74.06, 4.63], "tipo": "escombros", "descripcion": "Escombros en la entrada del colegio", "estado": "en_atencion", "creado_en": "2026-11-24T22:30:00Z"},
]


def _parse_iso(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).replace(tzinfo=None)


def run():
    db = SessionLocal()
    try:
        if db.query(Reporte).count() == 0:
            for m in MOCK_REPORTES:
                r = Reporte(
                    latitud=m["coordinates"][1],
                    longitud=m["coordinates"][0],
                    tipo=m["tipo"],
                    descripcion=m["descripcion"],
                    estado=m["estado"],
                    creado_en=_parse_iso(m["creado_en"]),
                    actualizado_en=_parse_iso(m["creado_en"]),
                )
                db.add(r)
        admin = db.query(Admin).filter(Admin.usuario == ADMIN_USER).first()
        if admin is None:
            db.add(Admin(usuario=ADMIN_USER, password_hash=hash_password(ADMIN_PASSWORD)))
        db.commit()
    finally:
        db.close()