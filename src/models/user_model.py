"""
User Database Model

Defines the User table schema with fields for authentication and RBAC.
"""

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func

from src.config.database import Base


class User(Base):
    """User model for authentication and role-based access control."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default="user")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    def __repr__(self) -> str:
        return "<User(id=%s, email=%s, role=%s)>" % (self.id, self.email, self.role)
