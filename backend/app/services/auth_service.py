"""Authentication business logic."""

import jwt
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.auth import Role, User, UserRole
from app.permissions.rbac import RoleName
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserSummary


def ensure_default_roles(db: Session) -> dict[str, Role]:
    """Ensure the 5 canonical roles exist in the database."""
    defaults = [
        (RoleName.CITIZEN.value, "Citizen", "Public citizen reporter"),
        (RoleName.FIELD_OFFICER.value, "Field Officer", "Municipal field execution officer"),
        (
            RoleName.DEPARTMENT_SUPERVISOR.value,
            "Department Supervisor",
            "Supervises department tasks and officers",
        ),
        (
            RoleName.DEPARTMENT_ADMIN.value,
            "Department Administrator",
            "Administers department operations and personnel",
        ),
        (RoleName.CITY_ADMIN.value, "City Administrator", "Full city-wide system administrator"),
    ]
    existing = {r.name: r for r in db.scalars(select(Role)).all()}
    created = False
    for name, display_name, desc in defaults:
        if name not in existing:
            role = Role(name=name, display_name=display_name, description=desc)
            db.add(role)
            existing[name] = role
            created = True
    if created:
        db.flush()
    return existing


def to_user_summary(user: User) -> UserSummary:
    """Convert User ORM model to UserSummary schema."""
    return UserSummary(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        phone=user.phone,
        is_active=user.is_active,
        roles=user.role_names,
    )


def register_citizen(db: Session, data: RegisterRequest) -> TokenResponse:
    """Register a new citizen account and issue tokens."""
    existing = db.scalar(
        select(User).where(User.email == data.email.lower(), User.deleted_at.is_(None))
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    roles = ensure_default_roles(db)
    user = User(
        email=data.email.lower(),
        full_name=data.full_name.strip(),
        phone=data.phone.strip() if data.phone else None,
        password_hash=hash_password(data.password),
        is_active=True,
    )
    db.add(user)
    db.flush()

    db.add(UserRole(user_id=user.id, role_id=roles[RoleName.CITIZEN.value].id))
    db.commit()
    db.refresh(user)

    return _issue_token_pair(user)


def authenticate_user(db: Session, data: LoginRequest) -> TokenResponse:
    """Validate credentials and issue access/refresh tokens."""
    user = db.scalar(
        select(User).where(User.email == data.email.lower(), User.deleted_at.is_(None))
    )
    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated.",
        )
    return _issue_token_pair(user)


def refresh_access_token(db: Session, refresh_token: str) -> TokenResponse:
    """Validate refresh token and issue a fresh token pair."""
    try:
        payload = decode_token(refresh_token)
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token.",
        ) from exc

    if payload.get("type") != "refresh":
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

    user = db.scalar(select(User).where(User.id == int(user_id), User.deleted_at.is_(None)))
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive.",
        )
    return _issue_token_pair(user)


def _issue_token_pair(user: User) -> TokenResponse:
    roles = user.role_names
    access = create_access_token(user.id, extra_claims={"roles": roles})
    refresh = create_refresh_token(user.id)
    return TokenResponse(
        access_token=access,
        refresh_token=refresh,
        user=to_user_summary(user),
    )
