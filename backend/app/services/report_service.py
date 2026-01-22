"""
Report Service
==============

PDF report generation for chain of custody.
"""

import io
from datetime import datetime
from typing import List

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image

from ..models.sample import Sample
from ..models.event import ChainEvent
from .qr_service import generate_qr_code


def generate_chain_of_custody_pdf(sample: Sample, events: List[ChainEvent]) -> bytes:
    """
    Generate a PDF chain of custody report for a sample.
    
    Args:
        sample: The sample object
        events: List of chain events
    
    Returns:
        PDF file content as bytes
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=0.75*inch,
        leftMargin=0.75*inch,
        topMargin=0.75*inch,
        bottomMargin=0.75*inch
    )
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=12,
        textColor=colors.darkblue
    )
    
    elements = []
    
    # Title
    elements.append(Paragraph("Chain of Custody Report", title_style))
    elements.append(Spacer(1, 0.25*inch))
    
    # Sample Information
    elements.append(Paragraph("Sample Information", styles['Heading2']))
    elements.append(Spacer(1, 0.1*inch))
    
    sample_data = [
        ["Sample ID:", sample.sample_id],
        ["Barcode:", sample.barcode or "N/A"],
        ["Sample Type:", sample.sample_type.value.title()],
        ["Status:", sample.status.value.title()],
        ["Patient ID:", sample.patient_id or "N/A"],
        ["Project ID:", sample.project_id or "N/A"],
        ["Collection Date:", sample.collection_date.strftime("%Y-%m-%d %H:%M") if sample.collection_date else "N/A"],
        ["Received Date:", sample.received_date.strftime("%Y-%m-%d %H:%M") if sample.received_date else "N/A"],
        ["Expiry Date:", sample.expiry_date.strftime("%Y-%m-%d") if sample.expiry_date else "N/A"],
        ["Storage Location:", sample.storage_location or "N/A"],
        ["Storage Conditions:", sample.storage_conditions or "N/A"],
        ["Container Type:", sample.container_type or "N/A"],
        ["Volume:", sample.volume or "N/A"],
    ]
    
    sample_table = Table(sample_data, colWidths=[2*inch, 4.5*inch])
    sample_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
    ]))
    elements.append(sample_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Chain of Custody Events
    elements.append(Paragraph("Chain of Custody Events", styles['Heading2']))
    elements.append(Spacer(1, 0.1*inch))
    
    if events:
        event_header = ["Date/Time", "Event", "From", "To", "Recorded By"]
        event_data = [event_header]
        
        for event in events:
            from_loc = event.from_location or "N/A"
            to_loc = event.to_location or "N/A"
            recorder = "N/A"
            if event.recorder:
                recorder = event.recorder.full_name or event.recorder.username
            
            event_data.append([
                event.timestamp.strftime("%Y-%m-%d %H:%M"),
                event.event_type.value.title(),
                from_loc[:20],
                to_loc[:20],
                recorder[:15],
            ])
        
        event_table = Table(event_data, colWidths=[1.3*inch, 1.2*inch, 1.5*inch, 1.5*inch, 1*inch])
        event_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        elements.append(event_table)
    else:
        elements.append(Paragraph("No chain of custody events recorded.", styles['Normal']))
    
    elements.append(Spacer(1, 0.3*inch))
    
    # QR Code
    elements.append(Paragraph("Sample QR Code", styles['Heading2']))
    elements.append(Spacer(1, 0.1*inch))
    
    qr_bytes = generate_qr_code(sample.sample_id, str(sample.id))
    qr_image = Image(io.BytesIO(qr_bytes), width=1.5*inch, height=1.5*inch)
    elements.append(qr_image)
    
    elements.append(Spacer(1, 0.3*inch))
    
    # Footer
    footer_text = f"Report generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}"
    elements.append(Paragraph(footer_text, styles['Normal']))
    elements.append(Paragraph("This document is an official chain of custody record.", styles['Normal']))
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    
    return buffer.getvalue()
