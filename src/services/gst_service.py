"""
GST Sync Service

Handles the business logic for syncing GST data from an external API.
Implements retry logic, timeout handling, and database persistence.
Simulates a 20% API failure rate for resilience testing.
"""

import json
import random
import uuid
from datetime import datetime, timezone

import httpx
from sqlalchemy.orm import Session

from src.config.settings import settings
from src.models.gst_model import GSTData
from src.utils.logger import get_logger, log_sync_event
from src.utils.retry import async_retry

logger = get_logger(__name__)

# Simulated external GST API URL
EXTERNAL_GST_API_URL = "https://jsonplaceholder.typicode.com/posts/1"


async def _call_external_gst_api() -> dict:
    """
    Call the external GST API with timeout handling.

    Simulates a 20% failure rate for resilience testing.
    Uses httpx async client with configurable timeout.

    Returns:
        Parsed JSON response from the external API.

    Raises:
        httpx.TimeoutException: If the request times out.
        httpx.HTTPStatusError: If the API returns an error status.
        RuntimeError: Simulated random failure (20% chance).
    """
    # Simulate 20% failure rate
    if random.random() < 0.20:
        raise RuntimeError(
            "Simulated external API failure (20% failure rate)"
        )

    async with httpx.AsyncClient(
        timeout=httpx.Timeout(settings.api_timeout)
    ) as client:
        response = await client.get(EXTERNAL_GST_API_URL)
        response.raise_for_status()
        return response.json()


@async_retry(
    max_retries=settings.api_max_retries,
    delay=settings.api_retry_delay,
    backoff_factor=2.0,
    exceptions=(httpx.TimeoutException, httpx.HTTPStatusError, RuntimeError),
)
async def fetch_gst_data_with_retry() -> dict:
    """
    Fetch GST data from external API with automatic retry logic.

    Retries on timeout, HTTP errors, and simulated failures.
    Uses exponential backoff between retries.

    Returns:
        Parsed JSON response from the external API.
    """
    return await _call_external_gst_api()


async def sync_gst_data(db: Session, user_id: int) -> dict:
    """
    Orchestrate the full GST sync operation.

    Steps:
        1. Log the sync attempt
        2. Fetch data from external API (with retries)
        3. Store data in the database
        4. Log the result

    Args:
        db: Database session.
        user_id: ID of the admin user who triggered the sync.

    Returns:
        Dict with sync result including status and stored record info.
    """
    log_sync_event(
        logger,
        user_id=user_id,
        operation="gst_sync",
        status="started",
        message="GST sync operation initiated",
    )

    try:
        # Fetch data from external API with retry logic
        api_response = await fetch_gst_data_with_retry()

        # Generate a unique external ID for this sync batch
        external_id = "GST-%s" % uuid.uuid4().hex[:12].upper()

        # Store synced data in database
        gst_record = GSTData(
            external_id=external_id,
            data=json.dumps(api_response),
            synced_by=user_id,
        )
        db.add(gst_record)
        db.commit()
        db.refresh(gst_record)

        log_sync_event(
            logger,
            user_id=user_id,
            operation="gst_sync",
            status="success",
            message="GST data synced successfully. Record ID: %s" % gst_record.id,
        )

        return {
            "status": "success",
            "record_id": gst_record.id,
            "external_id": gst_record.external_id,
            "synced_at": gst_record.synced_at.isoformat()
            if gst_record.synced_at
            else datetime.now(timezone.utc).isoformat(),
            "message": "GST data synced successfully",
        }

    except Exception as exc:
        log_sync_event(
            logger,
            user_id=user_id,
            operation="gst_sync",
            status="failure",
            message="GST sync failed after all retries: %s" % str(exc),
        )
        raise


def get_all_gst_records(db: Session) -> list[dict]:
    """
    Retrieve all GST data records from the database.

    Args:
        db: Database session.

    Returns:
        List of GST data records as dicts.
    """
    records = db.query(GSTData).order_by(GSTData.synced_at.desc()).all()
    return [
        {
            "id": record.id,
            "external_id": record.external_id,
            "data": json.loads(record.data) if record.data else None,
            "synced_at": record.synced_at.isoformat() if record.synced_at else None,
            "synced_by": record.synced_by,
        }
        for record in records
    ]
