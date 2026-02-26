"""
Retry Utility

Provides a configurable async retry decorator for handling transient failures
in external API calls. Logs each retry attempt.
"""

import asyncio
from functools import wraps
from typing import Callable, Any, Type

from src.utils.logger import get_logger

logger = get_logger(__name__)


def async_retry(
    max_retries: int = 3,
    delay: float = 1.0,
    backoff_factor: float = 2.0,
    exceptions: tuple[Type[Exception], ...] = (Exception,),
) -> Callable:
    """
    Async retry decorator with exponential backoff.

    Args:
        max_retries: Maximum number of retry attempts.
        delay: Initial delay between retries in seconds.
        backoff_factor: Multiplier applied to delay after each retry.
        exceptions: Tuple of exception types to catch and retry on.

    Returns:
        Decorated async function with retry logic.
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception = None
            current_delay = delay

            for attempt in range(1, max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                except exceptions as exc:
                    last_exception = exc
                    if attempt < max_retries:
                        logger.warning(
                            "Attempt %s/%s failed for %s: %s. "
                            "Retrying in %.1fs...",
                            attempt, max_retries,
                            func.__name__, exc, current_delay,
                            extra={
                                "user_id": "system",
                                "operation": "retry_%s" % func.__name__,
                                "status": "retry",
                            },
                        )
                        await asyncio.sleep(current_delay)
                        current_delay *= backoff_factor
                    else:
                        logger.error(
                            "All %s attempts failed for %s: %s",
                            max_retries, func.__name__, exc,
                            extra={
                                "user_id": "system",
                                "operation": "retry_%s" % func.__name__,
                                "status": "failure",
                            },
                        )

            raise last_exception  # type: ignore[misc]

        return wrapper

    return decorator
