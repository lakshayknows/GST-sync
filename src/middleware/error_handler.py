"""
Global Error Handler

Provides centralized exception handling for the FastAPI application.
Catches unhandled exceptions and returns structured JSON error responses.
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from src.utils.logger import get_logger

logger = get_logger(__name__)


def register_error_handlers(app: FastAPI) -> None:
    """
    Register global exception handlers with the FastAPI application.

    Args:
        app: The FastAPI application instance.
    """

    @app.exception_handler(HTTPException)
    async def http_exception_handler(
        request: Request, exc: HTTPException
    ) -> JSONResponse:
        """Handle FastAPI HTTP exceptions with structured response."""
        logger.warning(
            "HTTP %s: %s",
            exc.status_code, exc.detail,
            extra={
                "user_id": "unknown",
                "operation": "http_error",
                "status": "failure",
            },
        )
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "error": {
                    "code": exc.status_code,
                    "message": exc.detail,
                },
            },
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        """Handle request validation errors with structured response."""
        logger.warning(
            "Validation error: %s",
            exc.errors(),
            extra={
                "user_id": "unknown",
                "operation": "validation_error",
                "status": "failure",
            },
        )
        return JSONResponse(
            status_code=422,
            content={
                "success": False,
                "error": {
                    "code": 422,
                    "message": "Request validation failed",
                    "details": exc.errors(),
                },
            },
        )

    @app.exception_handler(Exception)
    async def global_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        """
        Catch-all handler for unhandled exceptions.
        Prevents system crashes and returns a safe error response.
        """
        logger.error(
            "Unhandled exception: %s: %s",
            type(exc).__name__, str(exc),
            extra={
                "user_id": "unknown",
                "operation": "unhandled_error",
                "status": "failure",
            },
        )
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": {
                    "code": 500,
                    "message": "An internal server error occurred",
                },
            },
        )
