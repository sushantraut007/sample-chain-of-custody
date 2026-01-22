"""
Reports API
===========

Endpoints for generating reports and analytics.
"""

from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from sqlalchemy import func

from ..database import get_db
from ..models.sample import Sample, SampleStatus
from ..models.event import ChainEvent
from ..models.audit import AuditLog
from ..models.user import User
from ..services.report_service import generate_chain_of_custody_pdf
from .deps import get_current_user

router = APIRouter()


@router.get("/expiring")
async def get_expiring_samples(
    days: int = 7,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    """Get samples expiring within the specified number of days."""
    cutoff_date = datetime.utcnow() + timedelta(days=days)
    
    samples = db.query(Sample).filter(
        Sample.is_deleted == "N",
        Sample.expiry_date.isnot(None),
        Sample.expiry_date <= cutoff_date,
        Sample.status.notin_([SampleStatus.DISPOSED, SampleStatus.LOST])
    ).order_by(Sample.expiry_date.asc()).all()
    
    return {
        "count": len(samples),
        "samples": [
            {
                "id": str(s.id),
                "sample_id": s.sample_id,
                "sample_type": s.sample_type.value,
                "expiry_date": s.expiry_date.isoformat() if s.expiry_date else None,
                "days_until_expiry": (s.expiry_date - datetime.utcnow()).days if s.expiry_date else None,
                "storage_location": s.storage_location,
            }
            for s in samples
        ]
    }


@router.get("/statistics")
async def get_statistics(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    """Get overall statistics for the dashboard."""
    # Total samples
    total_samples = db.query(Sample).filter(Sample.is_deleted == "N").count()
    
    # Samples by status
    status_counts = db.query(
        Sample.status,
        func.count(Sample.id)
    ).filter(Sample.is_deleted == "N").group_by(Sample.status).all()
    
    # Samples by type
    type_counts = db.query(
        Sample.sample_type,
        func.count(Sample.id)
    ).filter(Sample.is_deleted == "N").group_by(Sample.sample_type).all()
    
    # Recent events (last 24 hours)
    yesterday = datetime.utcnow() - timedelta(days=1)
    recent_events = db.query(ChainEvent).filter(
        ChainEvent.timestamp >= yesterday
    ).count()
    
    # Expired samples
    expired_count = db.query(Sample).filter(
        Sample.is_deleted == "N",
        Sample.expiry_date.isnot(None),
        Sample.expiry_date < datetime.utcnow(),
        Sample.status.notin_([SampleStatus.DISPOSED, SampleStatus.LOST])
    ).count()
    
    return {
        "total_samples": total_samples,
        "by_status": {s.value: c for s, c in status_counts},
        "by_type": {t.value: c for t, c in type_counts},
        "recent_events_24h": recent_events,
        "expired_samples": expired_count,
    }


@router.get("/samples/{sample_id}/audit")
async def get_sample_audit_trail(
    sample_id: str,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    """Get the complete audit trail for a sample."""
    # Find sample
    try:
        uuid_id = UUID(sample_id)
        sample = db.query(Sample).filter(Sample.id == uuid_id).first()
    except ValueError:
        sample = db.query(Sample).filter(Sample.sample_id == sample_id).first()
    
    if not sample:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sample not found"
        )
    
    # Get audit logs
    logs = db.query(AuditLog).filter(
        AuditLog.entity_type == "sample",
        AuditLog.entity_id == sample.id
    ).order_by(AuditLog.timestamp.desc()).all()
    
    return [
        {
            "id": str(log.id),
            "action": log.action.value,
            "user_id": str(log.user_id) if log.user_id else None,
            "user_name": log.user.full_name if log.user else None,
            "old_values": log.old_values,
            "new_values": log.new_values,
            "description": log.description,
            "ip_address": log.ip_address,
            "timestamp": log.timestamp.isoformat(),
        }
        for log in logs
    ]


@router.get("/samples/{sample_id}/report")
async def generate_sample_report(
    sample_id: str,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    """Generate a PDF chain of custody report for a sample."""
    # Find sample
    try:
        uuid_id = UUID(sample_id)
        sample = db.query(Sample).filter(Sample.id == uuid_id).first()
    except ValueError:
        sample = db.query(Sample).filter(Sample.sample_id == sample_id).first()
    
    if not sample or sample.is_deleted == "Y":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sample not found"
        )
    
    # Get chain events
    events = db.query(ChainEvent).filter(
        ChainEvent.sample_id == sample.id
    ).order_by(ChainEvent.timestamp.asc()).all()
    
    # Generate PDF
    pdf_content = generate_chain_of_custody_pdf(sample, events)
    
    return Response(
        content=pdf_content,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="COC-{sample.sample_id}.pdf"'
        }
    )
