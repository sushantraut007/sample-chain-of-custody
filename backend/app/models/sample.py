"""
Sample Model
============

Sample model representing laboratory samples being tracked.
"""

import uuid
import enum
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Enum, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from ..database import Base


class SampleType(str, enum.Enum):
    """Types of laboratory samples."""
    BLOOD = "blood"
    URINE = "urine"
    TISSUE = "tissue"
    SWAB = "swab"
    PLASMA = "plasma"
    SERUM = "serum"
    SALIVA = "saliva"
    STOOL = "stool"
    CSF = "csf"  # Cerebrospinal fluid
    OTHER = "other"


class SampleStatus(str, enum.Enum):
    """Sample lifecycle status."""
    COLLECTED = "collected"
    RECEIVED = "received"
    IN_TRANSIT = "in_transit"
    STORED = "stored"
    PROCESSING = "processing"
    ANALYZED = "analyzed"
    DISPOSED = "disposed"
    LOST = "lost"
    QUARANTINED = "quarantined"


class Sample(Base):
    """
    Sample model representing a laboratory sample.
    
    Tracks the complete lifecycle of a sample from collection to disposal,
    including all metadata required for regulatory compliance.
    
    Attributes:
        id: Internal UUID
        sample_id: Human-readable sample identifier (e.g., "S-2024-00001")
        barcode: Barcode/QR code value
        sample_type: Type of sample (blood, urine, etc.)
        status: Current status in lifecycle
        patient_id: Optional patient identifier
        project_id: Optional project/study identifier
        collection_date: When the sample was collected
        received_date: When the sample was received at the lab
        expiry_date: Sample expiration date
        storage_location: Current storage location
        storage_conditions: Required storage conditions (temp, etc.)
        container_type: Type of container
        volume: Sample volume with unit
        notes: Additional notes
        is_deleted: Soft delete flag
        created_by: User who created the record
        created_at: Record creation timestamp
        updated_at: Last update timestamp
    """
    __tablename__ = "samples"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sample_id = Column(String(50), unique=True, nullable=False, index=True)
    barcode = Column(String(100), unique=True, nullable=True, index=True)
    
    # Sample classification
    sample_type = Column(Enum(SampleType), nullable=False)
    status = Column(Enum(SampleStatus), default=SampleStatus.COLLECTED)
    
    # Linkages
    patient_id = Column(String(100), nullable=True, index=True)
    project_id = Column(String(100), nullable=True, index=True)
    
    # Dates
    collection_date = Column(DateTime, nullable=False)
    received_date = Column(DateTime, nullable=True)
    expiry_date = Column(DateTime, nullable=True)
    
    # Storage
    storage_location = Column(String(255), nullable=True)
    storage_conditions = Column(String(255), nullable=True)  # e.g., "-80°C", "Room temp"
    
    # Physical properties
    container_type = Column(String(100), nullable=True)
    volume = Column(String(50), nullable=True)  # e.g., "5 mL"
    
    # Metadata
    notes = Column(Text, nullable=True)
    is_deleted = Column(String(1), default="N")  # Soft delete
    
    # Audit fields
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    creator = relationship("User", back_populates="samples_created", foreign_keys=[created_by])
    chain_events = relationship("ChainEvent", back_populates="sample", order_by="ChainEvent.timestamp")
    
    def __repr__(self):
        return f"<Sample {self.sample_id}>"
    
    @property
    def current_location(self) -> str:
        """Get the current location from the latest chain event."""
        if self.chain_events:
            latest = max(self.chain_events, key=lambda e: e.timestamp)
            return latest.to_location or self.storage_location
        return self.storage_location or "Unknown"
    
    @property
    def is_expired(self) -> bool:
        """Check if the sample has expired."""
        if self.expiry_date:
            return datetime.utcnow() > self.expiry_date
        return False
