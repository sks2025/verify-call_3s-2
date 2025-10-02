from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from datetime import datetime
from typing import Optional, Dict, Any, List
import os

def generate_claim_verification_report_from_db(
    claim_detail_data: Dict[str, Any],
    claim_data: Dict[str, Any],
    meeting_data: Optional[Dict[str, Any]] = None,
    recording_data: Optional[Dict[str, Any]] = None,
    recordings_data: Optional[List[Dict[str, Any]]] = None,
    signatures_data: Optional[List[Dict[str, Any]]] = None,
    images_data: Optional[List[Dict[str, Any]]] = None,
    location_data: Optional[Dict[str, Any]] = None
) -> BytesIO:
    """Generate PDF report using claim details from DB"""

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=1*inch)

    elements = []

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=20,
        alignment=1,
        textColor=colors.darkblue
    )
    heading_style = ParagraphStyle(
        'Heading',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=12,
        textColor=colors.darkblue
    )

    # Title
    elements.append(Paragraph("VerifyCall - Claim Verification Report", title_style))
    elements.append(Spacer(1, 20))

    # Report metadata
    report_info = [
        ['Report Generated:', datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")],
        ['Report ID:', f"RPT-{datetime.now().strftime('%Y%m%d%H%M%S')}"],
        ['Verification Status:', 'COMPLETED' if recording_data else 'PENDING']
    ]
    report_table = Table(report_info, colWidths=[2*inch, 4*inch])
    report_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    elements.append(report_table)
    elements.append(Spacer(1, 20))

    # Claim Information Section
    elements.append(Paragraph("Claim Information", heading_style))
    claim_info = [
        ['Claim Number:', claim_data.get('claim_number', 'N/A')],
        ['Patient Mobile:', claim_data.get('patient_mobile', 'N/A')],
        ['Hospital Location:', f"{claim_data.get('hospital_city', 'N/A')}, {claim_data.get('hospital_state', 'N/A')}"],
        ['Language:', claim_data.get('language', 'N/A')],
        ['Claim Status:', claim_data.get('status', 'N/A')],
        ['Created Date:', claim_data.get('created_at', 'N/A')]
    ]
    claim_table = Table(claim_info, colWidths=[2*inch, 4*inch])
    claim_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightblue),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    elements.append(claim_table)
    elements.append(Spacer(1, 20))

    # Claim Detail Section
    elements.append(Paragraph("Claim Details", heading_style))
    claim_detail_info = []
    for key, value in claim_detail_data.items():
        if key == 'id' or key == 'claim_number' or key == 'created_at':
            continue
        label = key.replace('_', ' ').title()
        claim_detail_info.append([f"{label}:", str(value) if value is not None else 'N/A'])
    claim_detail_table = Table(claim_detail_info, colWidths=[2*inch, 4*inch])
    claim_detail_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightcyan),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
    ]))
    elements.append(claim_detail_table)
    elements.append(Spacer(1, 20))

    # Video Verification Section
    if meeting_data:
        elements.append(Paragraph("Video Verification Details", heading_style))
        meeting_info = [
            ['Session ID:', meeting_data.get('session_id', 'N/A')],
            ['Room Name:', meeting_data.get('room_name', 'N/A')],
            ['Patient Name:', meeting_data.get('patient_name', 'N/A')],
            ['Procedure:', meeting_data.get('procedure', 'N/A')],
            ['Meeting Status:', meeting_data.get('status', 'N/A')],
            ['Meeting Created:', meeting_data.get('created_at', 'N/A')]
        ]
        meeting_table = Table(meeting_info, colWidths=[2*inch, 4*inch])
        meeting_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgreen),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(meeting_table)
        elements.append(Spacer(1, 20))

    # Recording Information Section
    if recording_data:
        elements.append(Paragraph("Recording Information", heading_style))
        recording_info = [
            ['Recording ID:', str(recording_data.get('id', 'N/A'))],
            ['S3 Key:', recording_data.get('s3_key', 'N/A')],
            ['Recording URL:', recording_data.get('s3_url', 'N/A')],
            ['Duration (seconds):', str(recording_data.get('duration_sec', 'N/A'))],
            ['File Type:', recording_data.get('mime_type', 'N/A')],
            ['Recorded At:', recording_data.get('created_at', 'N/A')]
        ]
        recording_table = Table(recording_info, colWidths=[2*inch, 4*inch])
        recording_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightyellow),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(recording_table)
        elements.append(Spacer(1, 20))

        # Geolocation Information
        if recording_data.get('latitude') and recording_data.get('longitude'):
            elements.append(Paragraph("Geolocation Information", heading_style))
            geo_info = [
                ['Latitude:', str(recording_data.get('latitude', 'N/A'))],
                ['Longitude:', str(recording_data.get('longitude', 'N/A'))],
                ['Accuracy (meters):', str(recording_data.get('geo_accuracy_m', 'N/A'))],
                ['Location Verified:', 'YES' if recording_data.get('latitude') else 'NO']
            ]
            geo_table = Table(geo_info, colWidths=[2*inch, 4*inch])
            geo_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightcoral),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            elements.append(geo_table)
            elements.append(Spacer(1, 20))

    # Media Recordings Section
    if recordings_data:
        elements.append(Paragraph("Media Recordings", heading_style))
        for i, rec in enumerate(recordings_data[:3], 1):  # Limit to first 3 recordings
            rec_info = [
                [f'Recording {i} ID:', str(rec.get('recording_id', 'N/A'))],
                [f'File Name:', rec.get('file_name', 'N/A')],
                [f'URL:', rec.get('recording_url', 'N/A')],
                [f'Duration (sec):', str(rec.get('duration', 'N/A'))],
                [f'Size (bytes):', str(rec.get('file_size', 'N/A'))],
                [f'Status:', rec.get('status', 'N/A')],
                [f'Started At:', rec.get('started_at', 'N/A')],
                [f'Ended At:', rec.get('ended_at', 'N/A')]
            ]
            rec_table = Table(rec_info, colWidths=[2*inch, 4*inch])
            rec_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightyellow),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
            ]))
            elements.append(rec_table)
            elements.append(Spacer(1, 10))
        if len(recordings_data) > 3:
            elements.append(Paragraph(f"... and {len(recordings_data) - 3} more recordings", styles['Normal']))
        elements.append(Spacer(1, 20))

    # Signatures Section
    if signatures_data:
        elements.append(Paragraph("Digital Signatures", heading_style))
        for i, sig in enumerate(signatures_data[:2], 1):  # Limit to first 2 signatures
            sig_info = [
                [f'Signature {i} ID:', str(sig.get('signature_id', 'N/A'))],
                [f'URL:', sig.get('signature_url', 'N/A')],
                [f'Purpose:', sig.get('purpose', 'N/A')],
                [f'Signer Type:', sig.get('signer_type', 'N/A')],
                [f'Signer Name:', f"{sig.get('first_name', '')} {sig.get('last_name', '')}".strip()],
                [f'Email:', sig.get('email', 'N/A')],
                [f'Signed At:', sig.get('signed_at', 'N/A')]
            ]
            sig_table = Table(sig_info, colWidths=[2*inch, 4*inch])
            sig_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightgreen),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
            ]))
            elements.append(sig_table)
            elements.append(Spacer(1, 10))
        if len(signatures_data) > 2:
            elements.append(Paragraph(f"... and {len(signatures_data) - 2} more signatures", styles['Normal']))
        elements.append(Spacer(1, 20))

    # Images Section
    if images_data:
        elements.append(Paragraph("Captured Images", heading_style))
        for i, img in enumerate(images_data[:4], 1):  # Limit to first 4 images
            img_info = [
                [f'Image {i} ID:', str(img.get('image_id', 'N/A'))],
                [f'URL:', img.get('image_url', 'N/A')],
                [f'File Name:', img.get('file_name', 'N/A')],
                [f'Description:', img.get('description', 'N/A')],
                [f'Capturer Type:', img.get('capturer_type', 'N/A')],
                [f'Capturer Name:', f"{img.get('first_name', '')} {img.get('last_name', '')}".strip()],
                [f'Email:', img.get('email', 'N/A')],
                [f'Captured At:', img.get('captured_at', 'N/A')]
            ]
            img_table = Table(img_info, colWidths=[2*inch, 4*inch])
            img_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightblue),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
            ]))
            elements.append(img_table)
            elements.append(Spacer(1, 10))
        if len(images_data) > 4:
            elements.append(Paragraph(f"... and {len(images_data) - 4} more images", styles['Normal']))
        elements.append(Spacer(1, 20))

    # Media Location Information
    if location_data:
        elements.append(Paragraph("Media Location Verification", heading_style))
        loc_info = [
            ['Patient Latitude:', str(location_data.get('patient_latitude', 'N/A'))],
            ['Patient Longitude:', str(location_data.get('patient_longitude', 'N/A'))],
            ['Patient Address:', location_data.get('patient_address', 'N/A')],
            ['Patient Timestamp:', str(location_data.get('patient_timestamp', 'N/A'))],
            ['Patient Accuracy (m):', str(location_data.get('patient_accuracy', 'N/A'))],
            ['Doctor Latitude:', str(location_data.get('doctor_latitude', 'N/A'))],
            ['Doctor Longitude:', str(location_data.get('doctor_longitude', 'N/A'))],
            ['Doctor Address:', location_data.get('doctor_address', 'N/A')],
            ['Doctor Timestamp:', str(location_data.get('doctor_timestamp', 'N/A'))],
            ['Doctor Accuracy (m):', str(location_data.get('doctor_accuracy', 'N/A'))],
            ['Distance (km):', str(location_data.get('distance_kilometers', 'N/A'))],
            ['Distance (miles):', str(location_data.get('distance_miles', 'N/A'))],
            ['Status:', location_data.get('status', 'N/A')],
            ['Captured At:', str(location_data.get('captured_at', 'N/A'))],
            ['Last Updated:', str(location_data.get('last_updated', 'N/A'))]
        ]
        loc_table = Table(loc_info, colWidths=[2*inch, 4*inch])
        loc_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightcoral),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
        ]))
        elements.append(loc_table)
        elements.append(Spacer(1, 20))

    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer
