"""
Pydantic schemas for authentication endpoints.
"""

from pydantic import BaseModel, EmailStr, Field


class TokenResponse(BaseModel):
    """Response returned after successful authentication."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    """Decoded JWT payload."""
    sub: str  # user id
    role: str
    exp: int


class LoginRequest(BaseModel):
    """Credentials for login."""
    email: EmailStr
    password: str = Field(..., min_length=6)


class RegisterRequest(BaseModel):
    """Registration payload for a new Master user."""
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    first_name: str = Field(..., min_length=1, max_length=150)
    last_name: str = Field(..., min_length=1, max_length=150)


class RefreshTokenRequest(BaseModel):
    """Request body for refreshing an access token."""
    refresh_token: str
