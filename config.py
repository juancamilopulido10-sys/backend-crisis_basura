import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./crisis_basura.db")
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
ADMIN_USER = os.getenv("ADMIN_USER", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
FRONTEND_ORIGINS = [o.strip() for o in os.getenv(
    "FRONTEND_ORIGINS", "http://localhost:5500,http://127.0.0.1:5500"
).split(",") if o.strip()]
MAX_PHOTO_BYTES = 5 * 1024 * 1024
ALLOWED_PHOTO_MIMES = {"image/jpeg", "image/png", "image/webp"}