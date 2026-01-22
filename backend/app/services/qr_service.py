"""
QR Code Service
===============

QR code generation for sample tracking.
"""

import io
import hashlib
import qrcode
from qrcode.constants import ERROR_CORRECT_H

from ..config import settings


def generate_qr_code(sample_id: str, uuid: str) -> bytes:
    """
    Generate a QR code for a sample.
    
    The QR code contains:
    - Sample ID
    - UUID
    - Verification hash
    - URL for quick lookup
    
    Args:
        sample_id: Human-readable sample ID
        uuid: Internal UUID
    
    Returns:
        PNG image bytes
    """
    # Create verification hash
    hash_input = f"{sample_id}:{uuid}:{settings.SECRET_KEY}"
    verification_hash = hashlib.sha256(hash_input.encode()).hexdigest()[:8]
    
    # Build QR code data
    qr_data = {
        "sample_id": sample_id,
        "id": uuid,
        "hash": verification_hash,
        "url": f"{settings.QR_BASE_URL}/api/samples/{sample_id}",
    }
    
    # Format as compact string
    qr_content = f"LIMS:{sample_id}|{uuid}|{verification_hash}"
    
    # Create QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(qr_content)
    qr.make(fit=True)
    
    # Generate image
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to bytes
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    
    return buffer.getvalue()


def verify_qr_code(qr_content: str) -> dict:
    """
    Verify and parse QR code content.
    
    Args:
        qr_content: Raw QR code content string
    
    Returns:
        Parsed data with verification status
    """
    if not qr_content.startswith("LIMS:"):
        return {"valid": False, "error": "Invalid QR format"}
    
    try:
        data = qr_content[5:]  # Remove "LIMS:" prefix
        parts = data.split("|")
        
        if len(parts) != 3:
            return {"valid": False, "error": "Invalid QR structure"}
        
        sample_id, uuid, provided_hash = parts
        
        # Verify hash
        hash_input = f"{sample_id}:{uuid}:{settings.SECRET_KEY}"
        expected_hash = hashlib.sha256(hash_input.encode()).hexdigest()[:8]
        
        if provided_hash != expected_hash:
            return {
                "valid": False,
                "error": "Hash verification failed",
                "sample_id": sample_id,
                "uuid": uuid
            }
        
        return {
            "valid": True,
            "sample_id": sample_id,
            "uuid": uuid,
            "hash": provided_hash
        }
        
    except Exception as e:
        return {"valid": False, "error": str(e)}
