"""
Authentication Controller

Handles request flow for user registration and login.
Validates input, calls auth service, and returns structured responses.
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from src.services.auth_service import (
    get_user_by_email,
    create_user,
    verify_password,
    create_access_token,
)
from src.utils.logger import get_logger

logger = get_logger(__name__)


async def handle_register(
    email: str,
    password: str,
    role: str,
    db: Session,
) -> dict:
    """
    Handle user registration request.

    Validates that the email is not already registered, creates the user
    with a hashed password, and returns user info.

    Args:
        email: User's email address.
        password: User's plaintext password.
        role: User's role ('admin' or 'user').
        db: Database session.

    Returns:
        Dict with success status and user info.

    Raises:
        HTTPException 400: If email is already registered.
        HTTPException 400: If role is invalid.
    """
    # Validate role
    valid_roles = {"admin", "user"}
    if role not in valid_roles:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid role. Must be one of: %s" % ", ".join(valid_roles),
        )

    # Check if user already exists
    existing_user = get_user_by_email(db, email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email already exists",
        )

    # Create user
    user = create_user(db, email, password, role)

    return {
        "success": True,
        "data": {
            "id": user.id,
            "email": user.email,
            "role": user.role,
        },
        "message": "User registered successfully",
    }


async def handle_login(
    email: str,
    password: str,
    db: Session,
) -> dict:
    """
    Handle user login request.

    Validates credentials and returns a JWT access token.

    Args:
        email: User's email address.
        password: User's plaintext password.
        db: Database session.

    Returns:
        Dict with success status and JWT access token.

    Raises:
        HTTPException 401: If credentials are invalid.
    """
    # Find user by email
    user = get_user_by_email(db, email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # Verify password
    if not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # Generate JWT token
    token = create_access_token(user.id, user.role)

    logger.info(
        "User logged in: %s",
        email,
        extra={
            "user_id": user.id,
            "operation": "user_login",
            "status": "success",
        },
    )

    return {
        "success": True,
        "data": {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "email": user.email,
                "role": user.role,
            },
        },
        "message": "Login successful",
    }
