"""
GST Sync Controller

Handles request flow for GST sync and data retrieval operations.
Calls the service layer and returns structured JSON responses.
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from src.services.gst_service import sync_gst_data, get_all_gst_records
from src.utils.logger import get_logger

logger = get_logger(__name__)


async def handle_sync_gst(db: Session, user_id: int) -> dict:
    """
    Handle GST sync request.

    Orchestrates the sync operation by calling the service layer
    and returning a structured response.

    Args:
        db: Database session.
        user_id: ID of the admin user triggering the sync.

    Returns:
        Dict with sync result.

    Raises:
        HTTPException 502: If external API sync fails after all retries.
    """
    try:
        result = await sync_gst_data(db, user_id)
        return {
            "success": True,
            "data": result,
            "message": "GST data synced successfully",
        }
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="GST sync failed: %s" % str(exc),
        )
    except Exception as exc:
        logger.error(
            "Unexpected error during GST sync: %s",
            str(exc),
            extra={
                "user_id": user_id,
                "operation": "gst_sync_controller",
                "status": "failure",
            },
        )
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="GST sync failed due to an external service error",
        )


async def handle_get_gst_records(db: Session) -> dict:
    """
    Handle request to retrieve all GST data records.

    Args:
        db: Database session.

    Returns:
        Dict with list of GST data records.
    """
    records = get_all_gst_records(db)
    return {
        "success": True,
        "data": records,
        "count": len(records),
        "message": "GST records retrieved successfully",
    }
