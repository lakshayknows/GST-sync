"""
Authentication Routes

Defines API endpoints for user registration and login.
Routes delegate to the auth controller — no business logic here.
"""

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from src.config.database import get_db
from src.controllers.auth_controller import handle_register, handle_login

router = APIRouter(prefix="/auth", tags=["Authentication"])


# ─── Request Schemas ─────────────────────────────────────────────────────────


class RegisterRequest(BaseModel):
    """Schema for user registration request."""

    email: EmailStr = Field(..., description="User email address")
    password: str = Field(
        ..., min_length=8, description="Password (minimum 8 characters)"
    )
    role: str = Field(
        default="user",
        description="User role: 'admin' or 'user'",
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "email": "user@example.com",
                    "password": "<your-secure-password>",
                    "role": "admin",
                }
            ]
        }
    }


class LoginRequest(BaseModel):
    """Schema for user login request."""

    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., description="User password")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "email": "user@example.com",
                    "password": "<your-secure-password>",
                }
            ]
        }
    }


# ─── Endpoints ───────────────────────────────────────────────────────────────


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Create a new user account with email, password, and role.",
)
async def register(
    request: RegisterRequest,
    db: Session = Depends(get_db),
):
    """Register a new user with hashed password."""
    return await handle_register(
        email=request.email,
        password=request.password,
        role=request.role,
        db=db,
    )


@router.post(
    "/login",
    status_code=status.HTTP_200_OK,
    summary="User login",
    description="Authenticate with email and password to receive a JWT token.",
)
async def login(
    request: LoginRequest,
    db: Session = Depends(get_db),
):
    """Authenticate user and return JWT access token."""
    return await handle_login(
        email=request.email,
        password=request.password,
        db=db,
    )
