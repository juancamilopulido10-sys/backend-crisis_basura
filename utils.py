import io
from PIL import Image
from config import MAX_PHOTO_BYTES, ALLOWED_PHOTO_MIMES


def process_photo(file_bytes: bytes, content_type: str):
    """Valida y procesa una foto. Retorna (bytes_jpeg, mime) o lanza ValueError."""
    if len(file_bytes) > MAX_PHOTO_BYTES:
        raise ValueError("La foto supera los 5 MB")
    if content_type not in ALLOWED_PHOTO_MIMES:
        raise ValueError("Formato de foto no permitido (solo JPG/PNG/WEBP)")
    try:
        img = Image.open(io.BytesIO(file_bytes))
        img.load()
    except Exception:
        raise ValueError("Archivo de imagen invalido")
    # Eliminar metadata (EXIF) convirtiendo a RGB sin info
    if img.mode in ("RGBA", "P", "LA"):
        img = img.convert("RGB")
    elif img.mode != "RGB":
        img = img.convert("RGB")
    max_side = 1280
    img.thumbnail((max_side, max_side))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85, optimize=True)
    return buf.getvalue(), "image/jpeg"