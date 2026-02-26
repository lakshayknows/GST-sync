"""
Structured Logging Utility

Provides a configured logger with structured JSON-like formatting.
Logs include timestamp, user_id, and operation status.
Never logs sensitive data (passwords, tokens, secrets).
"""

import logging
import sys
from datetime import datetime, timezone


class StructuredFormatter(logging.Formatter):
    """Custom formatter that outputs structured log entries."""

    def format(self, record: logging.LogRecord) -> str:
        timestamp = datetime.now(timezone.utc).isoformat()
        user_id = getattr(record, "user_id", "system")
        operation = getattr(record, "operation", "general")
        status = getattr(record, "status", "info")

        log_entry = (
            '{"timestamp": "%s", '
            '"level": "%s", '
            '"user_id": "%s", '
            '"operation": "%s", '
            '"status": "%s", '
            '"message": "%s"}'
        ) % (
            timestamp,
            record.levelname,
            user_id,
            operation,
            status,
            record.getMessage().replace('"', '\\"'),
        )
        return log_entry


def get_logger(name: str) -> logging.Logger:
    """
    Create and return a structured logger instance.

    Args:
        name: Logger name (usually module name).

    Returns:
        Configured logging.Logger instance.
    """
    logger = logging.getLogger(name)

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(StructuredFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)

    return logger


def log_sync_event(
    logger: logging.Logger,
    user_id: int | str,
    operation: str,
    status: str,
    message: str,
) -> None:
    """
    Log a GST sync event with structured context.

    Args:
        logger: Logger instance.
        user_id: ID of the user performing the operation.
        operation: Operation name (e.g., 'gst_sync').
        status: Status of the operation ('success', 'failure', 'retry').
        message: Human-readable log message.
    """
    extra = {
        "user_id": user_id,
        "operation": operation,
        "status": status,
    }

    if status == "failure":
        logger.error(message, extra=extra)
    elif status == "retry":
        logger.warning(message, extra=extra)
    else:
        logger.info(message, extra=extra)
