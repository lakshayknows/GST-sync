"""
GST Sync Routes

Defines API endpoints for GST data sync and retrieval.
Routes delegate to the GST controller — no business logic here.

RBAC enforced: POST /sync-gst requires admin role.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.config.database import get_db
from src.controllers.gst_controller import handle_sync_gst, handle_get_gst_records
from src.middleware.auth_middleware import get_current_user
from src.middleware.rbac_middleware import require_admin
from src.models.user_model import User

router = APIRouter(tags=["GST Sync"])


# ─── Endpoints ───────────────────────────────────────────────────────────────


@router.post(
    "/sync-gst",
    status_code=status.HTTP_200_OK,
    summary="Trigger GST data sync",
    description=(
        "Fetch GST data from the external API and store it in the database. "
        "Admin-only endpoint. Includes automatic retry logic on failure."
    ),
)
async def sync_gst(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """
    Trigger GST sync from external API.

    - **Requires authentication** (Bearer JWT)
    - **Requires admin role**
    - Calls external API with retry logic
    - Stores synced data in database
    """
    return await handle_sync_gst(db=db, user_id=current_user.id)


@router.get(
    "/gst-records",
    status_code=status.HTTP_200_OK,
    summary="Get all GST records",
    description="Retrieve all synced GST data records. Requires authentication.",
)
async def get_gst_records(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Retrieve all synced GST data records.

    - **Requires authentication** (Bearer JWT)
    - Available to both admin and user roles
    """
    return await handle_get_gst_records(db=db)
