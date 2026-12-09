"""Alembic migration environment configuration."""

from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context

from app.core.config import get_settings
from app.models.auth import Permission, Role, User, UserRole  # noqa: F401
from app.models.base import Base
from app.models.citizen import CitizenProfile  # noqa: F401
from app.models.civic_ops import (  # noqa: F401
    RoadIssue,
    WasteCollection,
    WasteVehicle,
    WaterIssue,
)
from app.models.complaint import (  # noqa: F401
    Complaint,
    ComplaintAssignment,
    ComplaintAttachment,
    ComplaintCategory,
    ComplaintStatusHistory,
    Feedback,
)
from app.models.department import Department, Officer  # noqa: F401
from app.models.field_ops import FieldTask, InspectionReport  # noqa: F401
from app.models.geo import CityZone, Location  # noqa: F401
from app.models.system import Announcement, AuditLog, Notification  # noqa: F401

config = context.config
settings = get_settings()
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
