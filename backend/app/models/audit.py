"""
Audit Log Model
===============

Immutable audit trail for all system changes.
"""

import uuid
import enum
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Enum, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from ..database import Base


class AuditAction(str, enum.Enum):
    """Types of auditable actions."""
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    VIEW = "view"
    EXPORT = "export"
    LOGIN = "login"
    LOGOUT = "logout"


class AuditLog(Base):
    """
    Audit Log model for compliance tracking.
    
    Records all changes to system data with before/after values,
    user information, and timestamps for complete audit trails.
    
    Attributes:
        id: Unique log entry identifier
        entity_type: Type of entity modified (sample, event, user, etc.)
        entity_id: ID of the modified entity
        action: Type of action performed
        user_id: User who performed the action
        old_values: JSON of values before change
        new_values: JSON of values after change
        ip_address: Client IP address
        user_agent: Client user agent
        timestamp: When the action occurred
    """
    __tablename__ = "audit_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # What was changed
    entity_type = Column(String(100), nullable=False, index=True)
    entity_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    action = Column(Enum(AuditAction), nullable=False)
    
    # Who made the change
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    
    # Change details
    old_values = Column(JSONB, nullable=True)
    new_values = Column(JSONB, nullable=True)
    description = Column(Text, nullable=True)
    
    # Request context
    ip_address = Column(String(45), nullable=True)  # Supports IPv6
    user_agent = Column(String(500), nullable=True)
    
    # Timestamp
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    user = relationship("User", back_populates="audit_logs")
    
    def __repr__(self):
        return f"<AuditLog {self.action.value} on {self.entity_type}:{self.entity_id}>"
