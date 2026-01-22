"""
Sample Schemas
==============

Pydantic schemas for sample-related operations.
"""

from datetime import datetime
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, Field

from ..models.sample import SampleType, SampleStatus


class SampleBase(BaseModel):
    """Base sample schema with common fields."""
    sample_type: SampleType
    patient_id: Optional[str] = None
    project_id: Optional[str] = None
    collection_date: datetime
    expiry_date: Optional[datetime] = None
    storage_location: Optional[str] = None
    storage_conditions: Optional[str] = None
    container_type: Optional[str] = None
    volume: Optional[str] = None
    notes: Optional[str] = None


class SampleCreate(SampleBase):
    """Schema for creating a new sample."""
    sample_id: Optional[str] = None  # Auto-generated if not provided
    barcode: Optional[str] = None


class SampleUpdate(BaseModel):
    """Schema for updating a sample."""
    sample_type: Optional[SampleType] = None
    status: Optional[SampleStatus] = None
    patient_id: Optional[str] = None
    project_id: Optional[str] = None
    expiry_date: Optional[datetime] = None
    storage_location: Optional[str] = None
    storage_conditions: Optional[str] = None
    container_type: Optional[str] = None
    volume: Optional[str] = None
    notes: Optional[str] = None


class SampleResponse(SampleBase):
    """Schema for sample responses."""
    id: UUID
    sample_id: str
    barcode: Optional[str] = None
    status: SampleStatus
    received_date: Optional[datetime] = None
    is_deleted: str
    created_by: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime
    current_location: Optional[str] = None
    is_expired: bool = False
    chain_event_count: int = 0
    
    class Config:
        from_attributes = True


class SampleListResponse(BaseModel):
    """Schema for paginated sample list."""
    items: List[SampleResponse]
    total: int
    page: int
    page_size: int
    pages: int


class SampleWithChain(SampleResponse):
    """Sample response including chain of custody events."""
    chain_events: List["ChainEventResponse"] = []


# Forward reference for circular import
from .event import ChainEventResponse
SampleWithChain.model_rebuild()
