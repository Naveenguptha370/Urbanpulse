"""Pydantic schemas for authentication and user identity."""

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    """Citizen self-registration payload."""

    email: EmailStr
    full_name: str = Field(min_length=2, max_length=150)
    phone: str | None = Field(default=None, max_length=30)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    """Email + password login payload."""

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class RefreshRequest(BaseModel):
    """Refresh token exchange payload."""

    refresh_token: str = Field(min_length=10)


class UserSummary(BaseModel):
    """Public-safe authenticated user summary."""

    id: int
    email: EmailStr
    full_name: str
    phone: str | None = None
    is_active: bool
    roles: list[str]


class TokenResponse(BaseModel):
    """JWT token pair and user metadata."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserSummary
