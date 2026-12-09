"""Role-based access control (RBAC) dependencies and role definitions."""

from enum import StrEnum

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_token
from app.models.auth import User


class RoleName(StrEnum):
    """Canonical 5-role hierarchy in UrbanPulse."""

    CITIZEN = "citizen"
    FIELD_OFFICER = "field_officer"
    DEPARTMENT_SUPERVISOR = "department_supervisor"
    DEPARTMENT_ADMIN = "department_admin"
    CITY_ADMIN = "city_admin"


MUNICIPAL_ROLES = {
    RoleName.FIELD_OFFICER.value,
    RoleName.DEPARTMENT_SUPERVISOR.value,
    RoleName.DEPARTMENT_ADMIN.value,
    RoleName.CITY_ADMIN.value,
}

SUPERVISOR_AND_ABOVE = {
    RoleName.DEPARTMENT_SUPERVISOR.value,
    RoleName.DEPARTMENT_ADMIN.value,
    RoleName.CITY_ADMIN.value,
}

ADMIN_ROLES = {
    RoleName.DEPARTMENT_ADMIN.value,
    RoleName.CITY_ADMIN.value,
}

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Resolve authenticated user from Bearer JWT access token."""
    if credentials is None or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials were not provided.",
        )

    try:
        payload = decode_token(credentials.credentials)
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token.",
        ) from exc

    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type.",
        )

    user_id = payload.get("sub")
    if not user_id or not str(user_id).isdigit():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token subject.",
        )

    stmt = select(User).where(User.id == int(user_id), User.deleted_at.is_(None))
    user = db.scalar(stmt)
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found or inactive.",
        )
    return user


def require_roles(*allowed_roles: str):
    """Dependency factory enforcing that the current user holds at least one allowed role."""

    allowed_set = set(allowed_roles)

    def _checker(current_user: User = Depends(get_current_user)) -> User:
        user_roles = set(current_user.role_names)
        if not user_roles.intersection(allowed_set):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action.",
            )
        return current_user

    return _checker
