import hashlib
from pathlib import Path
from fastapi import HTTPException, status

ALLOWED_EXTENSIONS = {
    "image": {".jpg", ".jpeg", ".png", ".webp"},
    "video": {".mp4", ".mov", ".avi"},
    "audio": {".wav", ".mp3", ".m4a"},
}

ALLOWED_MIME_TYPES = {
    "image": {"image/jpeg", "image/png", "image/webp"},
    "video": {"video/mp4", "video/quicktime", "video/x-msvideo", "video/avi"},
    "audio": {"audio/wav", "audio/x-wav", "audio/mpeg", "audio/mp3", "audio/mp4", "audio/x-m4a", "audio/aac"},
}


def detect_media_type(filename: str, content_type: str | None) -> str:
    ext = Path(filename).suffix.lower()
    for media_type, exts in ALLOWED_EXTENSIONS.items():
        if ext in exts:
            if content_type and content_type not in ALLOWED_MIME_TYPES[media_type]:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"MIME type '{content_type}' does not match extension '{ext}'.",
                )
            return media_type
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=f"Unsupported file extension '{ext}'.",
    )


def compute_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
