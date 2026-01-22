"""
Samples API
===========

CRUD operations for laboratory samples.
"""

import io
from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query, Response
from sqlalchemy.orm import Session
from sqlalchemy import or_

from ..database import get_db
from ..models.sample import Sample, SampleStatus
from ..models.user import User
from ..schemas.sample import SampleCreate, SampleUpdate, SampleResponse, SampleListResponse
from ..services.qr_service import generate_qr_code
from ..services.audit_service import log_action
from .deps import get_current_user, require_auth, get_client_ip
from fastapi import Request

router = APIRouter()


def generate_sample_id(db: Session) -> str:
    """Generate a unique sample ID."""
    year = datetime.now().year
    prefix = f"S-{year}-"
    
    # Find the last sample ID for this year
    last_sample = db.query(Sample).filter(
        Sample.sample_id.like(f"{prefix}%")
    ).order_by(Sample.sample_id.desc()).first()
    
    if last_sample:
        last_num = int(last_sample.sample_id.split("-")[-1])
        new_num = last_num + 1
    else:
        new_num = 1
    
    return f"{prefix}{new_num:05d}"


@router.post("", response_model=SampleResponse, status_code=status.HTTP_201_CREATED)
async def create_sample(
    sample_data: SampleCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    """
    Create a new sample.
    
    - **sample_type**: Type of sample (blood, urine, tissue, etc.)
    - **collection_date**: When the sample was collected
    - **patient_id**: Optional patient identifier
    - **project_id**: Optional project identifier
    """
    # Generate sample ID if not provided
    sample_id = sample_data.sample_id or generate_sample_id(db)
    
    # Check for duplicate sample ID
    if db.query(Sample).filter(Sample.sample_id == sample_id).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Sample ID {sample_id} already exists"
        )
    
    # Create sample
    sample = Sample(
        sample_id=sample_id,
        barcode=sample_data.barcode or sample_id,
        sample_type=sample_data.sample_type,
        patient_id=sample_data.patient_id,
        project_id=sample_data.project_id,
        collection_date=sample_data.collection_date,
        expiry_date=sample_data.expiry_date,
        storage_location=sample_data.storage_location,
        storage_conditions=sample_data.storage_conditions,
        container_type=sample_data.container_type,
        volume=sample_data.volume,
        notes=sample_data.notes,
        created_by=current_user.id if current_user else None,
    )
    
    db.add(sample)
    db.commit()
    db.refresh(sample)
    
    # Log audit
    await log_action(
        db=db,
        entity_type="sample",
        entity_id=sample.id,
        action="create",
        user_id=current_user.id if current_user else None,
        new_values={"sample_id": sample.sample_id, "sample_type": sample.sample_type.value},
        ip_address=get_client_ip(request),
        description=f"Created sample {sample.sample_id}"
    )
    
    return SampleResponse(
        **sample.__dict__,
        current_location=sample.storage_location,
        is_expired=sample.is_expired,
        chain_event_count=0
    )


@router.get("", response_model=SampleListResponse)
async def list_samples(
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    status: Optional[SampleStatus] = None,
    sample_type: Optional[str] = None,
    current_user: Optional[User] = Depends(get_current_user)
):
    """
    List all samples with pagination and filtering.
    
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20, max: 100)
    - **search**: Search in sample_id, patient_id, barcode
    - **status**: Filter by status
    - **sample_type**: Filter by sample type
    """
    query = db.query(Sample).filter(Sample.is_deleted == "N")
    
    # Apply filters
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Sample.sample_id.ilike(search_term),
                Sample.patient_id.ilike(search_term),
                Sample.barcode.ilike(search_term),
            )
        )
    
    if status:
        query = query.filter(Sample.status == status)
    
    if sample_type:
        query = query.filter(Sample.sample_type == sample_type)
    
    # Get total count
    total = query.count()
    
    # Paginate
    samples = query.order_by(Sample.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    # Build response
    items = []
    for sample in samples:
        items.append(SampleResponse(
            **sample.__dict__,
            current_location=sample.current_location,
            is_expired=sample.is_expired,
            chain_event_count=len(sample.chain_events)
        ))
    
    return SampleListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size
    )


@router.get("/{sample_id}", response_model=SampleResponse)
async def get_sample(
    sample_id: str,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    """Get a sample by ID (UUID or sample_id string)."""
    # Try to find by UUID first, then by sample_id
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
    
    return SampleResponse(
        **sample.__dict__,
        current_location=sample.current_location,
        is_expired=sample.is_expired,
        chain_event_count=len(sample.chain_events)
    )


@router.put("/{sample_id}", response_model=SampleResponse)
async def update_sample(
    sample_id: str,
    sample_data: SampleUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """Update a sample."""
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
    
    # Store old values for audit
    old_values = {
        "status": sample.status.value if sample.status else None,
        "storage_location": sample.storage_location,
    }
    
    # Update fields
    update_data = sample_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(sample, field, value)
    
    db.commit()
    db.refresh(sample)
    
    # Log audit
    await log_action(
        db=db,
        entity_type="sample",
        entity_id=sample.id,
        action="update",
        user_id=current_user.id,
        old_values=old_values,
        new_values=update_data,
        ip_address=get_client_ip(request),
        description=f"Updated sample {sample.sample_id}"
    )
    
    return SampleResponse(
        **sample.__dict__,
        current_location=sample.current_location,
        is_expired=sample.is_expired,
        chain_event_count=len(sample.chain_events)
    )


@router.delete("/{sample_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_sample(
    sample_id: str,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """Soft delete a sample."""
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
    
    # Soft delete
    sample.is_deleted = "Y"
    db.commit()
    
    # Log audit
    await log_action(
        db=db,
        entity_type="sample",
        entity_id=sample.id,
        action="delete",
        user_id=current_user.id,
        ip_address=get_client_ip(request),
        description=f"Deleted sample {sample.sample_id}"
    )
    
    return None


@router.get("/{sample_id}/qr")
async def get_sample_qr(
    sample_id: str,
    db: Session = Depends(get_db)
):
    """Get QR code image for a sample."""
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
    
    # Generate QR code
    qr_image = generate_qr_code(sample.sample_id, str(sample.id))
    
    return Response(
        content=qr_image,
        media_type="image/png",
        headers={
            "Content-Disposition": f'inline; filename="{sample.sample_id}-qr.png"'
        }
    )
