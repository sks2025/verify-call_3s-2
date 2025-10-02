#!/usr/bin/env python3
"""
Sample PDF generation to show how URLs will appear
This creates a sample PDF without needing database
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from io import BytesIO
from datetime import datetime

def create_sample_pdf():
    """Create a sample PDF with images and recordings tables"""
    
    # Create PDF buffer
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch)
    
    story = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a237e'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'Heading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#283593'),
        spaceAfter=12
    )
    
    normal_style = styles['Normal']
    
    # Title
    story.append(Paragraph("Sample Claim Report with Download URLs", title_style))
    story.append(Spacer(1, 0.3*inch))
    
    # Claim Info
    story.append(Paragraph("Claim Information", heading_style))
    claim_data = [
        ["Claim Number:", "CLAIM001"],
        ["Patient Mobile:", "1234567890"],
        ["Status:", "Open"]
    ]
    claim_table = Table(claim_data, colWidths=[2*inch, 4*inch])
    claim_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e3f2fd')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
    ]))
    story.append(claim_table)
    story.append(Spacer(1, 0.5*inch))
    
    # Images Section
    story.append(Paragraph("Images (Sample Data)", heading_style))
    story.append(Spacer(1, 0.1*inch))
    
    # Sample image data with visible URLs
    image_data = [["#", "Type", "Format", "Size", "Download URL"]]
    
    sample_images = [
        (1, "Doctor Selfie", "PNG", "150 KB", "http://localhost:5000/api/webrtc/images/1/download"),
        (2, "Patient Image", "JPG", "200 KB", "http://localhost:5000/api/webrtc/images/2/download"),
        (3, "Signature", "PNG", "50 KB", "http://localhost:5000/api/webrtc/images/3/download")
    ]
    
    for idx, img_type, fmt, size, url in sample_images:
        url_text = f'<link href="{url}" color="blue"><u>{url}</u></link>'
        image_data.append([
            str(idx),
            img_type,
            fmt,
            size,
            Paragraph(url_text, ParagraphStyle('URLStyle', parent=normal_style, fontSize=8, leading=10))
        ])
    
    image_table = Table(image_data, colWidths=[0.3*inch, 1.3*inch, 0.7*inch, 0.7*inch, 4*inch])
    image_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3949ab')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')])
    ]))
    
    story.append(image_table)
    story.append(Spacer(1, 0.5*inch))
    
    # Recordings Section
    story.append(Paragraph("Video Recordings (Sample Data)", heading_style))
    story.append(Spacer(1, 0.1*inch))
    
    # Sample recording data with visible URLs
    recording_data = [["#", "Type", "Format", "Duration", "Download URL"]]
    
    sample_recordings = [
        (1, "Screen Recording", "WEBM", "120s", "http://localhost:5000/api/webrtc/recordings/1/download"),
        (2, "Camera Recording", "MP4", "60s", "http://localhost:5000/api/webrtc/recordings/2/download"),
        (3, "S3 Recording", "WEBM", "180s", "https://s3.amazonaws.com/bucket/recording.webm")
    ]
    
    for idx, rec_type, fmt, duration, url in sample_recordings:
        url_text = f'<link href="{url}" color="blue"><u>{url}</u></link>'
        recording_data.append([
            str(idx),
            rec_type,
            fmt,
            duration,
            Paragraph(url_text, ParagraphStyle('RecURLStyle', parent=normal_style, fontSize=8, leading=10))
        ])
    
    recording_table = Table(recording_data, colWidths=[0.3*inch, 1.5*inch, 0.7*inch, 0.7*inch, 3.8*inch])
    recording_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#c62828')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ffebee')])
    ]))
    
    story.append(recording_table)
    story.append(Spacer(1, 0.5*inch))
    
    # Note
    note_text = """
    <b>Note:</b> यह एक sample PDF है जो दिखाता है कि images और videos के download URLs कैसे दिखेंगे।
    <br/><br/>
    <b>Features:</b>
    <br/>• URLs नीले रंग में underlined हैं
    <br/>• URLs clickable हैं (PDF में)
    <br/>• Full URL visible है ताकि copy किया जा सके
    <br/><br/>
    <b>Actual PDF में:</b>
    <br/>• Database से real data आएगा
    <br/>• Actual image और video URLs होंगे
    <br/>• Google Maps location भी दिखेगा
    """
    story.append(Paragraph(note_text, normal_style))
    
    # Footer
    story.append(Spacer(1, 0.3*inch))
    footer = f"Sample generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    story.append(Paragraph(footer, ParagraphStyle('Footer', parent=normal_style, fontSize=8, textColor=colors.grey)))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    
    return buffer

if __name__ == "__main__":
    print("\n" + "="*60)
    print("Creating Sample PDF with Download URLs")
    print("="*60 + "\n")
    
    try:
        pdf_buffer = create_sample_pdf()
        
        filename = "sample_claim_report_with_urls.pdf"
        with open(filename, 'wb') as f:
            f.write(pdf_buffer.read())
        
        print(f"✅ Sample PDF created successfully!")
        print(f"   Filename: {filename}")
        print(f"\n📄 PDF में दिखेगा:")
        print("   • Images table with download URLs")
        print("   • Videos table with download URLs")
        print("   • URLs नीले रंग में clickable")
        print(f"\n💡 Open करें:")
        print(f"   open {filename}")
        print("\n" + "="*60 + "\n")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
