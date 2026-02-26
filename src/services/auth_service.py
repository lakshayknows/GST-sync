"""
Authentication Service

Handles password hashing, verification, JWT generation, and JWT validation.
All secrets are loaded from environment configuration.
"""

from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from src.config.settings import settings
from src.models.user_model import User
from src.utils.logger import get_logger

logger = get_logger(__name__)

# Password hashing context using bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    Hash a plaintext password using bcrypt.

    Args:
        password: Plaintext password to hash.

    Returns:
        Bcrypt-hashed password string.
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plaintext password against a bcrypt hash.

    Args:
        plain_password: Plaintext password to verify.
        hashed_password: Stored bcrypt hash.

    Returns:
        True if the password matches, False otherwise.
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(user_id: int, role: str) -> str:
    """
    Generate a JWT access token.

    Payload includes user_id, role, and expiration time.
    JWT secret is loaded from environment variables.

    Args:
        user_id: The user's database ID.
        role: The user's role (admin or user).

    Returns:
        Encoded JWT string.
    """
    subject = "%s" % int(user_id)
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.jwt_expiration_minutes
    )
    payload = {
        "sub": subject,
        "role": role,
        "exp": expire,
        "iat": datetime.now(timezone.utc),
    }
    token = jwt.encode(
        payload,
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )
    # NOTE: token value is NEVER logged
    return token


def decode_access_token(token: str) -> Optional[dict]:
    """
    Decode and validate a JWT access token.

    Args:
        token: Encoded JWT string.

    Returns:
        Decoded payload dict if valid, None if invalid or expired.
    """
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
        )
        return payload
    except JWTError:
        return None


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """
    Retrieve a user by email address.

    Args:
        db: Database session.
        email: User's email address.

    Returns:
        User instance if found, None otherwise.
    """
    return db.query(User).filter(User.email == email).first()


def create_user(db: Session, email: str, password: str, role: str = "user") -> User:
    """
    Create a new user with hashed password.

    Args:
        db: Database session.
        email: User's email address.
        password: Plaintext password (will be hashed before storage).
        role: User role, defaults to 'user'.

    Returns:
        Newly created User instance.
    """
    hashed = hash_password(password)
    user = User(email=email, password_hash=hashed, role=role)
    db.add(user)
    db.commit()
    db.refresh(user)

    logger.info(
        "User created: %s with role: %s",
        email, role,
        extra={
            "user_id": user.id,
            "operation": "user_registration",
            "status": "success",
        },
    )
    return user
