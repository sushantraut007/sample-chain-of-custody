"""
Chain Event Model
=================

Model for tracking custody transfer events in the chain of custody.
"""

import uuid
import enum
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Enum, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from ..database import Base


class EventType(str, enum.Enum):
    """Types of chain of custody events."""
    COLLECTED = "collected"
    RECEIVED = "received"
    TRANSFERRED = "transferred"
    STORED = "stored"
    RETRIEVED = "retrieved"
    PROCESSING = "processing"
    ANALYZED = "analyzed"
    ALIQUOTED = "aliquoted"
    SHIPPED = "shipped"
    DISPOSED = "disposed"
    QUARANTINED = "quarantined"
    RELEASED = "released"


class ChainEvent(Base):
    """
    Chain of Custody Event model.
    
    Records every custody transfer or status change for a sample,
    creating an immutable audit trail for regulatory compliance.
    
    Attributes:
        id: Unique event identifier
        sample_id: Reference to the sample
        event_type: Type of custody event
        from_location: Source location
        to_location: Destination location
        from_custodian_id: User transferring custody
        to_custodian_id: User receiving custody
        reason: Reason for the transfer
        notes: Additional notes
        signature: Digital signature or confirmation
        temperature: Temperature at time of event (if applicable)
        timestamp: When the event occurred
        recorded_by: User who recorded the event
        recorded_at: When the event was recorded in the system
    """
    __tablename__ = "chain_events"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sample_id = Column(UUID(as_uuid=True), ForeignKey("samples.id"), nullable=False, index=True)
    
    # Event details
    event_type = Column(Enum(EventType), nullable=False)
    from_location = Column(String(255), nullable=True)
    to_location = Column(String(255), nullable=True)
    
    # Custodians
    from_custodian_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    to_custodian_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    
    # Additional details
    reason = Column(String(500), nullable=True)
    notes = Column(Text, nullable=True)
    signature = Column(String(255), nullable=True)  # Digital signature or confirmation code
    temperature = Column(String(50), nullable=True)  # e.g., "-20°C"
    
    # Timestamps
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    recorded_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    recorded_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    sample = relationship("Sample", back_populates="chain_events")
    from_custodian = relationship("User", foreign_keys=[from_custodian_id])
    to_custodian = relationship("User", foreign_keys=[to_custodian_id])
    recorder = relationship("User", back_populates="chain_events_recorded", foreign_keys=[recorded_by])
    
    def __repr__(self):
        return f"<ChainEvent {self.event_type.value} for sample {self.sample_id}>"
