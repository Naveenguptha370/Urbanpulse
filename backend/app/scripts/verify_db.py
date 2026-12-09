"""Verify local PostgreSQL connectivity from SQLAlchemy."""

import sys

from sqlalchemy import text

from app.core.database import engine


def verify_connection() -> bool:
    """Execute a lightweight SELECT 1 against PostgreSQL."""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version();"))
            version = result.scalar_one()
            print(f"[OK] Connected to PostgreSQL: {version}")
            return True
    except Exception as exc:
        print(f"[ERROR] PostgreSQL connection failed: {exc}", file=sys.stderr)
        return False


if __name__ == "__main__":
    sys.exit(0 if verify_connection() else 1)
