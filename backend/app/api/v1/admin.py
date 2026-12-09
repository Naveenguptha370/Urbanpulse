"""System Administration & Audit Logs REST API endpoints (/api/v1/admin)."""

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.auth import User, UserRole
from app.models.system import AuditLog
from app.permissions.rbac import ADMIN_ROLES, RoleName, require_roles
from app.services.auth_service import ensure_default_roles

router = APIRouter(prefix="/admin", tags=["Administration"])


class AdminUserOut(BaseModel):
    id: int
    email: str
    full_name: str
    is_active: bool
    roles: list[str]


class RoleAssignRequest(BaseModel):
    role_name: RoleName


class AuditLogOut(BaseModel):
    id: int
    actor_email: str | None = None
    action: str
    entity_type: str
    entity_id: str | None = None
    details: str | None = None
    created_at: datetime


@router.get("/users", response_model=list[AdminUserOut])
def list_users(
    _: User = Depends(require_roles(*ADMIN_ROLES)),
    db: Session = Depends(get_db),
) -> list[AdminUserOut]:
    """List platform users and their assigned roles."""
    users = db.scalars(select(User).where(User.deleted_at.is_(None)).order_by(User.id)).all()
    return [
        AdminUserOut(
            id=u.id,
            email=u.email,
            full_name=u.full_name,
            is_active=u.is_active,
            roles=u.role_names,
        )
        for u in users
    ]


@router.post("/users/{user_id}/role", response_model=AdminUserOut)
def assign_user_role(
    user_id: int,
    payload: RoleAssignRequest,
    actor: User = Depends(require_roles(RoleName.CITY_ADMIN.value)),
    db: Session = Depends(get_db),
) -> AdminUserOut:
    """Replace or assign a role to a user and record an audit log."""
    target = db.scalar(select(User).where(User.id == user_id, User.deleted_at.is_(None)))
    if target is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    roles = ensure_default_roles(db)
    role = roles[payload.role_name.value]

    # Clear existing and assign selected role
    for ur in list(target.user_roles):
        db.delete(ur)
    db.flush()
    db.add(UserRole(user_id=target.id, role_id=role.id))
    db.add(
        AuditLog(
            actor_id=actor.id,
            actor_email=actor.email,
            action="ROLE_ASSIGNED",
            entity_type="user",
            entity_id=str(target.id),
            details=f"Assigned role '{role.name}' to {target.email}",
        )
    )
    db.commit()
    db.refresh(target)
    return AdminUserOut(
        id=target.id,
        email=target.email,
        full_name=target.full_name,
        is_active=target.is_active,
        roles=target.role_names,
    )


@router.get("/audit-logs", response_model=list[AuditLogOut])
def list_audit_logs(
    _: User = Depends(require_roles(*ADMIN_ROLES)),
    db: Session = Depends(get_db),
) -> list[AuditLogOut]:
    """List immutable administrative audit logs."""
    logs = db.scalars(select(AuditLog).order_by(desc(AuditLog.created_at)).limit(100)).all()
    return [
        AuditLogOut(
            id=log.id,
            actor_email=log.actor_email,
            action=log.action,
            entity_type=log.entity_type,
            entity_id=log.entity_id,
            details=log.details,
            created_at=log.created_at,
        )
        for log in logs
    ]
