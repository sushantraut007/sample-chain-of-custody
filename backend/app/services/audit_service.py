"""
Audit Service
=============

Audit logging for compliance tracking.
"""

from typing import Any, Dict, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from ..models.audit import AuditLog, AuditAction


async def log_action(
    db: Session,
    entity_type: str,
    entity_id: Optional[UUID],
    action: str,
    user_id: Optional[UUID] = None,
    old_values: Optional[Dict[str, Any]] = None,
    new_values: Optional[Dict[str, Any]] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
    description: Optional[str] = None
) -> AuditLog:
    """
    Log an auditable action.
    
    Args:
        db: Database session
        entity_type: Type of entity (sample, event, user)
        entity_id: ID of the entity
        action: Action performed (create, update, delete)
        user_id: User who performed the action
        old_values: Values before the change
        new_values: Values after the change
        ip_address: Client IP address
        user_agent: Client user agent
        description: Human-readable description
    
    Returns:
        Created AuditLog entry
    """
    # Map action string to enum
    action_map = {
        "create": AuditAction.CREATE,
        "update": AuditAction.UPDATE,
        "delete": AuditAction.DELETE,
        "view": AuditAction.VIEW,
        "export": AuditAction.EXPORT,
        "login": AuditAction.LOGIN,
        "logout": AuditAction.LOGOUT,
    }
    
    audit_action = action_map.get(action.lower(), AuditAction.UPDATE)
    
    # Create audit log entry
    log = AuditLog(
        entity_type=entity_type,
        entity_id=entity_id,
        action=audit_action,
        user_id=user_id,
        old_values=old_values,
        new_values=new_values,
        ip_address=ip_address,
        user_agent=user_agent,
        description=description,
    )
    
    db.add(log)
    # Note: Commit is handled by the calling function
    
    return log
