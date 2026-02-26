"""
RBAC (Role-Based Access Control) Middleware / Dependency

Provides role-checking dependencies that enforce authorization
at the route level using FastAPI dependency injection.
"""

from typing import Callable

from fastapi import Depends, HTTPException, status

from src.middleware.auth_middleware import get_current_user
from src.models.user_model import User


def require_role(required_role: str) -> Callable:
    """
    Factory that creates a FastAPI dependency to enforce role-based access.

    Usage:
        @router.post("/admin-only", dependencies=[Depends(require_role("admin"))])
        async def admin_endpoint():
            ...

    Args:
        required_role: The role string required to access the route.

    Returns:
        A FastAPI dependency function that checks the user's role.
    """

    async def role_checker(
        current_user: User = Depends(get_current_user),
    ) -> User:
        """
        Verify the authenticated user has the required role.

        Args:
            current_user: Authenticated user from JWT middleware.

        Returns:
            The authenticated user if role matches.

        Raises:
            HTTPException 403: If the user lacks the required role.
        """
        if current_user.role != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied. Required role: %s" % required_role,
            )
        return current_user

    return role_checker


# Pre-built convenience dependencies
require_admin = require_role("admin")
require_user = require_role("user")
