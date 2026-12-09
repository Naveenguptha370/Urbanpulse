"""Health check endpoint."""

from datetime import UTC, datetime

from fastapi import APIRouter

router = APIRouter(tags=["Health"])


@router.get("/health")
def health_check() -> dict[str, str]:
    """Return service liveness status."""
    return {
        "status": "ok",
        "service": "urbanpulse-api",
        "timestamp": datetime.now(UTC).isoformat(),
    }
