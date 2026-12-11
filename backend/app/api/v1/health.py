"""Health check endpoint."""

from datetime import UTC, datetime
from time import monotonic

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db

router = APIRouter(tags=["Health"])
_STARTED_AT = monotonic()


def _uptime_seconds() -> int:
    """Return process uptime in whole seconds."""
    return int(monotonic() - _STARTED_AT)


@router.get("/health")
def health_check(db: Session = Depends(get_db)) -> dict[str, object]:
    """Return service liveness and database readiness status."""
    settings = get_settings()
    try:
        db.execute(text("SELECT 1"))
        database_status = "connected"
        overall_status = "ok"
    except SQLAlchemyError:
        database_status = "unavailable"
        overall_status = "degraded"

    return {
        "status": overall_status,
        "service": settings.APP_NAME,
        "environment": settings.APP_ENV,
        "database": database_status,
        "timestamp": datetime.now(UTC).isoformat(),
        "uptime_seconds": _uptime_seconds(),
        "checks": {"database": database_status},
    }
