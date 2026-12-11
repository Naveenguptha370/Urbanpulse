from datetime import UTC, datetime
from time import monotonic

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.session import get_db

router = APIRouter(tags=["Health"])
_STARTED_AT = monotonic()


def _uptime_seconds() -> int:
    return int(monotonic() - _STARTED_AT)


@router.get("/health", summary="API & Database Health Check")
def health_check(db: Session = Depends(get_db)) -> dict:
    settings = get_settings()
    try:
        db.execute(text("SELECT 1"))
        database_status = "connected"
        overall_status = "healthy"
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
        "checks": {
            "database": database_status,
        },
    }
