"""
Chain Event Schemas
===================

Pydantic schemas for chain of custody events.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel

from ..models.event import EventType


class ChainEventBase(BaseModel):
    """Base chain event schema."""
    event_type: EventType
    from_location: Optional[str] = None
    to_location: Optional[str] = None
    reason: Optional[str] = None
    notes: Optional[str] = None
    temperature: Optional[str] = None


class ChainEventCreate(ChainEventBase):
    """Schema for creating a new chain event."""
    from_custodian_id: Optional[UUID] = None
    to_custodian_id: Optional[UUID] = None
    signature: Optional[str] = None
    timestamp: Optional[datetime] = None  # Defaults to now if not provided


class ChainEventResponse(ChainEventBase):
    """Schema for chain event responses."""
    id: UUID
    sample_id: UUID
    from_custodian_id: Optional[UUID] = None
    to_custodian_id: Optional[UUID] = None
    signature: Optional[str] = None
    timestamp: datetime
    recorded_by: Optional[UUID] = None
    recorded_at: datetime
    from_custodian_name: Optional[str] = None
    to_custodian_name: Optional[str] = None
    recorder_name: Optional[str] = None
    
    class Config:
        from_attributes = True
