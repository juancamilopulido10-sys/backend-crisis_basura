# Backend — Mapa de Basuras y Escombros

API REST con FastAPI + SQLite/PostgreSQL que implementa `docs/api-contract.md`.

## Requisitos
- Python 3.11+

## Instalación
```bash
pip install -r requirements.txt
cp .env.example .env   # opcional; hay valores por defecto para desarrollo
```

## Ejecución
```bash
uvicorn main:app --host 0.0.0.0 --port 3000 --reload
```

- API: http://localhost:3000
- Health: http://localhost:3000/health
- Docs (Swagger): http://localhost:3000/docs

## Credenciales de admin (desarrollo)
- usuario: `admin`
- password: `admin123`

Configurables por variables de entorno `ADMIN_USER` / `ADMIN_PASSWORD`.

## Variables de entorno (Render/producción)
- `DATABASE_URL` — Postgres en producción; SQLite por defecto en desarrollo.
- `SECRET_KEY` — clave larga y aleatoria (no usar el valor por defecto).
- `ADMIN_PASSWORD` — contraseña distinta de `admin123`.
- `FRONTEND_ORIGINS` — incluir la URL del frontend en Render.

## Notas
- La base de datos se crea automáticamente al arrancar.
- Al primer arranque se siembran los 5 reportes mock de Bogotá y el usuario admin.
- CORS habilitado para `http://localhost:5500` (frontend).