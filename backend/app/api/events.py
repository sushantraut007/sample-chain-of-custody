"""
Chain Events API
================

Endpoints for chain of custody events.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.sample import Sample, SampleStatus
from ..models.event import ChainEvent, EventType
from ..models.user import User
from ..schemas.event import ChainEventCreate, ChainEventResponse
from ..services.audit_service import log_action
from .deps import get_current_user, require_auth, get_client_ip

router = APIRouter()


# Map event types to sample statuses
EVENT_STATUS_MAP = {
    EventType.COLLECTED: SampleStatus.COLLECTED,
    EventType.RECEIVED: SampleStatus.RECEIVED,
    EventType.TRANSFERRED: SampleStatus.IN_TRANSIT,
    EventType.STORED: SampleStatus.STORED,
    EventType.PROCESSING: SampleStatus.PROCESSING,
    EventType.ANALYZED: SampleStatus.ANALYZED,
    EventType.DISPOSED: SampleStatus.DISPOSED,
    EventType.QUARANTINED: SampleStatus.QUARANTINED,
}


@router.post("/samples/{sample_id}/events", response_model=ChainEventResponse, status_code=status.HTTP_201_CREATED)
async def create_chain_event(
    sample_id: str,
    event_data: ChainEventCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    """
    Record a new chain of custody event.
    
    - **event_type**: Type of custody event
    - **from_location**: Source location
    - **to_location**: Destination location
    - **reason**: Reason for the transfer
    - **notes**: Additional notes
    """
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
    
    # Create event
    event = ChainEvent(
        sample_id=sample.id,
        event_type=event_data.event_type,
        from_location=event_data.from_location or sample.storage_location,
        to_location=event_data.to_location,
        from_custodian_id=event_data.from_custodian_id,
        to_custodian_id=event_data.to_custodian_id,
        reason=event_data.reason,
        notes=event_data.notes,
        signature=event_data.signature,
        temperature=event_data.temperature,
        timestamp=event_data.timestamp or datetime.utcnow(),
        recorded_by=current_user.id if current_user else None,
    )
    
    db.add(event)
    
    # Update sample status based on event type
    if event_data.event_type in EVENT_STATUS_MAP:
        sample.status = EVENT_STATUS_MAP[event_data.event_type]
    
    # Update storage location if to_location is provided
    if event_data.to_location:
        sample.storage_location = event_data.to_location
    
    # Update received date if this is a receive event
    if event_data.event_type == EventType.RECEIVED and not sample.received_date:
        sample.received_date = event.timestamp
    
    db.commit()
    db.refresh(event)
    
    # Log audit
    await log_action(
        db=db,
        entity_type="chain_event",
        entity_id=event.id,
        action="create",
        user_id=current_user.id if current_user else None,
        new_values={
            "sample_id": str(sample.id),
            "event_type": event_data.event_type.value,
            "to_location": event_data.to_location
        },
        ip_address=get_client_ip(request),
        description=f"Recorded {event_data.event_type.value} event for sample {sample.sample_id}"
    )
    
    # Build response with user names
    from_name = None
    to_name = None
    recorder_name = None
    
    if event.from_custodian:
        from_name = event.from_custodian.full_name or event.from_custodian.username
    if event.to_custodian:
        to_name = event.to_custodian.full_name or event.to_custodian.username
    if event.recorder:
        recorder_name = event.recorder.full_name or event.recorder.username
    
    return ChainEventResponse(
        **event.__dict__,
        from_custodian_name=from_name,
        to_custodian_name=to_name,
        recorder_name=recorder_name
    )


@router.get("/samples/{sample_id}/chain", response_model=list[ChainEventResponse])
async def get_chain_of_custody(
    sample_id: str,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    """Get the complete chain of custody for a sample."""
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
    
    # Get all events ordered by timestamp
    events = db.query(ChainEvent).filter(
        ChainEvent.sample_id == sample.id
    ).order_by(ChainEvent.timestamp.asc()).all()
    
    result = []
    for event in events:
        from_name = None
        to_name = None
        recorder_name = None
        
        if event.from_custodian:
            from_name = event.from_custodian.full_name or event.from_custodian.username
        if event.to_custodian:
            to_name = event.to_custodian.full_name or event.to_custodian.username
        if event.recorder:
            recorder_name = event.recorder.full_name or event.recorder.username
        
        result.append(ChainEventResponse(
            **event.__dict__,
            from_custodian_name=from_name,
            to_custodian_name=to_name,
            recorder_name=recorder_name
        ))
    
    return result
