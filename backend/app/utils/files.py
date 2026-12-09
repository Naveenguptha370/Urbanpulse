"""File upload sanitization utilities."""

from pathlib import Path


def safe_extension(filename: str | None, default: str = ".png") -> str:
    """Return normalized lowercase file extension."""
    ext = Path(filename or "").suffix.lower()
    return ext if ext in {".jpg", ".jpeg", ".png", ".webp"} else default
