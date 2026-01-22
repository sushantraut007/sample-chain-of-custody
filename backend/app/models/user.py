"""
User Model
==========

User model for authentication and authorization.
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from ..database import Base


class User(Base):
    """
    User model representing system users (lab technicians, managers, etc.).
    
    Attributes:
        id: Unique identifier
        email: User email address (unique)
        username: Display name
        hashed_password: Bcrypt hashed password
        full_name: User's full name
        role: User role (admin, technician, viewer)
        is_active: Whether the user account is active
        created_at: Account creation timestamp
        updated_at: Last update timestamp
    """
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    role = Column(String(50), default="technician")  # admin, technician, viewer
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    samples_created = relationship("Sample", back_populates="creator", foreign_keys="Sample.created_by")
    chain_events_recorded = relationship("ChainEvent", back_populates="recorder", foreign_keys="ChainEvent.recorded_by")
    audit_logs = relationship("AuditLog", back_populates="user")
    
    def __repr__(self):
        return f"<User {self.username}>"
