"""
GST Data Database Model

Defines the GST data table schema for storing synced GST records.
"""

from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func

from src.config.database import Base


class GSTData(Base):
    """GST data model for storing synced GST records from external API."""

    __tablename__ = "gst_data"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    external_id = Column(String(255), index=True, nullable=False)
    data = Column(Text, nullable=False)
    synced_at = Column(DateTime(timezone=True), server_default=func.now())
    synced_by = Column(Integer, nullable=True)  # User ID who triggered the sync

    def __repr__(self) -> str:
        return (
            "<GSTData(id=%s, external_id=%s, synced_at=%s)>"
            % (self.id, self.external_id, self.synced_at)
        )
