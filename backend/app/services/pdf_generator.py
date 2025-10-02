import requests
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from datetime import datetime
from typing import Optional, Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload

from app.db.models import (
    Claim, ClaimDetails, Meeting, Recording, Images, Location,
    MediaRecordings, MediaSignatures, MediaImages, MediaLocationData
)


def full_url(path: str, base_url: str = "") -> str:
    """Generate full URL from path"""
    if path and not path.startswith("http"):
        return f"{base_url}{path if path.startswith('/') else '/' + path}"
    return path


def fetch_image(url: str) -> Optional[BytesIO]:
    """Fetch image from URL and return BytesIO object"""
    try:
        resp = requests.get(url, timeout=10)
        if resp.status_code == 200:
            return BytesIO(resp.content)
    except Exception:
        return None
    return None


def google_map_image(lat: float, lng: float, api_key: str) -> Optional[BytesIO]:
    """Generate Google Maps static image"""
    if not (lat and lng and api_key):
        return None
    url = (f"https://maps.googleapis.com/maps/api/staticmap?"
           f"center={lat},{lng}&zoom=16&size=400x250&markers=color:red%7C{lat},{lng}"
           f"&key={api_key}")
    return fetch_image(url)


async def fetch_claim_data_from_db(
    session: AsyncSession,
    claim_number: str
) -> Dict[str, Any]:
    """Fetch all claim-related data from database and WebRTC API"""
    
    print(f"DEBUG: Fetching claim data for claim_number: {claim_number}")
    
    # Fetch main claim data
    claim_result = await session.execute(
        select(Claim).where(Claim.claim_number == claim_number)
    )
    claim = claim_result.scalar_one_or_none()
    
    if not claim:
        print(f"DEBUG: Claim with claim_number {claim_number} NOT FOUND in database")
        raise ValueError(f"Claim {claim_number} not found")
    
    print(f"DEBUG: Found claim with ID: {claim.id}, claim_number: {claim.claim_number}")
    
    # Fetch claim details
    claim_details_result = await session.execute(
        select(ClaimDetails).where(ClaimDetails.claim_number == claim_number)
    )
    claim_details = claim_details_result.scalar_one_or_none()
    
    # Fetch meetings
    meetings_result = await session.execute(
        select(Meeting).where(Meeting.claim_id == claim.id)
        .options(selectinload(Meeting.recordings))
    )
    meetings = meetings_result.scalars().all()
    
    print(f"DEBUG: About to fetch WebRTC media with claim_id: {claim.id}")
    # Fetch media data from WebRTC API
    webrtc_media_data = await fetch_webrtc_media_data(claim.id, claim_number)
    
    return {
        "claim": claim,
        "claim_details": claim_details,
        "meetings": meetings,
        "recordings": webrtc_media_data.get("recordings", []),
        "images": webrtc_media_data.get("images", []),
        "location": webrtc_media_data.get("location"),
        "media_recordings": [],
        "media_signatures": [],
        "media_images": [],
        "media_location": None
    }

async def fetch_webrtc_media_data(claim_id: int, claim_number: str) -> Dict[str, Any]:
    """Fetch media data from WebRTC API"""
    import httpx
    
    try:
        # Call the WebRTC media API - use claim_id (numeric) not claim_number
        webrtc_url = f"http://localhost:5000/api/webrtc/claims/{claim_number}/media"
        print(f"DEBUG: Fetching WebRTC media from URL: {webrtc_url} for claim ID: {claim_id} {claim_number}")
        print(f"DEBUG: Claim ID being used: {claim_id}, Type: {type(claim_id)}")
        print(f"DEBUG: Claim number being used: {claim_number}, Type: {type(claim_number)}")
        
        async with httpx.AsyncClient(timeout=httpx.Timeout(600000.0)) as client:
            response = await client.get(webrtc_url)
            print(f"DEBUG: WebRTC API Response Status: {response.status_code}")
            
            # Check if claim_id not found (404)
            if response.status_code == 404:
                try:
                    error_detail = response.json().get('detail', f'Claim ID {claim_id} not found')
                except:
                    error_detail = f'Claim ID {claim_id} not found'
                print(f"ERROR: {error_detail}")
                raise ValueError(f"No media data found for claim ID {claim_id}. Please ensure the claim exists and has media data.")
            
            response.raise_for_status()
            data = response.json()
            print(f"DEBUG: WebRTC API Response Data: {data}")
            return data
            
    except ValueError as ve:
        # Re-raise ValueError so it propagates up with the proper message
        raise ve
    except httpx.TimeoutException as te:
        print(f"ERROR: Timeout fetching WebRTC media data: {te}")
        raise ValueError(f"Timeout while fetching media data for claim ID {claim_id}. The WebRTC service may be slow or unavailable.")
    except httpx.HTTPStatusError as he:
        print(f"ERROR: HTTP Error - {he}")
        if he.response.status_code == 404:
            raise ValueError(f"No media data found for claim ID {claim_id}. Please ensure the claim exists and has media data.")
        raise ValueError(f"Failed to fetch media data (HTTP {he.response.status_code}): {str(he)}")
    except httpx.ConnectError as ce:
        print(f"ERROR: Connection Error - {ce}")
        raise ValueError(f"Cannot connect to WebRTC service. Please ensure the service is running.")
    except Exception as e:
        print(f"ERROR: Failed to fetch WebRTC media data: {e}")
        print(f"DEBUG: Exception type: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        # Don't silently return empty data - raise the error
        raise ValueError(f"Failed to fetch WebRTC media data: {str(e)}")


def generate_claim_verification_report_from_db(
    claim_data: Dict[str, Any],
    google_api_key: Optional[str] = None,
    base_url: str = ""
) -> BytesIO:
    """Generate PDF report from database data"""
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.75*inch, rightMargin=0.75*inch, leftMargin=0.75*inch)
    elements = []
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle("Title", parent=styles["Heading1"], fontSize=18, spaceAfter=20, alignment=1, textColor=colors.HexColor('#1f4e79'))
    section_style = ParagraphStyle("Section", parent=styles["Heading2"], fontSize=14, spaceBefore=15, backColor=colors.HexColor('#f8f9fa'), borderPadding=6, borderColor=colors.HexColor('#2c5f88'), borderWidth=1, borderRadius=4, textColor=colors.HexColor('#2c5f88'))
    table_header_style = ParagraphStyle("TableHeader", parent=styles["Normal"], fontSize=10, textColor=colors.HexColor('#1f4e79'), spaceAfter=6, spaceBefore=6)
    table_body_style = ParagraphStyle("TableBody", parent=styles["Normal"], fontSize=10, textColor=colors.black, spaceAfter=3)
    url_style = ParagraphStyle("URL", parent=styles["Normal"], fontSize=10, textColor=colors.HexColor('#007bff'), underline=True)

    def spaced_table(data, col_widths=None, row_colors=None):
        """Build a nice-looking table."""
        tbl = Table(data, colWidths=col_widths or [2*inch, 4*inch])
        style = TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor('#e3f2fd')),
            ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
        ])
        if row_colors:
            for i, color in row_colors.items():
                style.add("BACKGROUND", (0, i), (-1, i), colors.HexColor(color))
        tbl.setStyle(style)
        return tbl

    # Get data
    claim = claim_data.get("claim")
    claim_details = claim_data.get("claim_details")
    meetings = claim_data.get("meetings", [])
    recordings = claim_data.get("recordings", [])
    images = claim_data.get("images", [])
    location = claim_data.get("location")
    media_recordings = claim_data.get("media_recordings", [])
    media_signatures = claim_data.get("media_signatures", [])
    media_images = claim_data.get("media_images", [])
    media_location = claim_data.get("media_location")

    # --- Header ---
    elements.append(Paragraph("VerifyCall", title_style))
    elements.append(Paragraph("Claim Verification Report", title_style))
    elements.append(Spacer(1, 8))

    # --- Report Metadata ---
    nowstr = datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
    has_recordings = len(recordings) > 0 or len(media_recordings) > 0
    meta_data = [
        ['Report Generated', nowstr],
        ['Report ID', f"RPT-{datetime.now().strftime('%Y%m%d%H%M%S')}"],
        ['Verification Status', Paragraph('<font color="#155724"><b>COMPLETED</b></font>' if has_recordings else '<font color="#856404"><b>PENDING</b></font>', styles['Normal'])],
    ]
    elements.append(spaced_table(meta_data))
    elements.append(Spacer(1, 12))

    # --- Claim Information ---
    elements.append(Paragraph("Claim Information", section_style))
    info_data = [
        ['Claim Number', str(claim.claim_number) if claim else "NA"],
        ['Patient Mobile', str(claim.patient_mobile) if claim else "NA"],
        ['Hospital Location', f"{claim.hospital_city if claim else 'NA'}, {claim.hospital_state if claim else 'NA'}"],
        ['Language', str(claim.language) if claim else "NA"],
        ['Claim Status', str(claim.status) if claim else "NA"],
        ['Created Date', str(claim.created_at) if claim else "NA"],
    ]
    elements.append(spaced_table(info_data))
    elements.append(Spacer(1, 12))

    # --- Claim Details Section ---
    if claim_details:
        elements.append(Paragraph("Claim Details", section_style))
        claimdetailinfo = []
        for key, value in claim_details.__dict__.items():
            if key in ('id', 'claim_number', 'created_at', '_sa_instance_state'):
                continue
            if value is not None:
                label = key.replace('_', ' ').title()
                claimdetailinfo.append([label, str(value)])
        elements.append(spaced_table(claimdetailinfo))
        elements.append(Spacer(1, 10))

    # --- Video Verification Section ---
    if meetings:
        elements.append(Paragraph("Video Verification Details", section_style))
        for meeting in meetings:
            meetinginfo = [
                ['Session ID', str(meeting.session_id)],
                ['Room Name', str(meeting.room_name)],
                ['Patient Name', str(meeting.patient_name) if meeting.patient_name else "NA"],
                ['Procedure', str(meeting.procedure) if meeting.procedure else "NA"],
                ['Meeting Status', str(meeting.status)],
                ['Meeting Created', str(meeting.created_at)],
            ]
            elements.append(spaced_table(meetinginfo))
            elements.append(Spacer(1, 6))

    # --- All Media in Table Format with Download Links and Location ---
    has_media = (recordings or media_recordings or images or media_images)
    if has_media:
        elements.append(Paragraph("All Media Files with Download Links", section_style))
        elements.append(Spacer(1, 8))
        
        # Create comprehensive media table
        media_table_data = []
        # Header row
        media_table_data.append([
            Paragraph('<b>Type</b>', table_header_style),
            Paragraph('<b>File Name</b>', table_header_style),
            Paragraph('<b>Details</b>', table_header_style),
            Paragraph('<b>Download Link</b>', table_header_style),
            Paragraph('<b>Location</b>', table_header_style)
        ])
        
        # Get location info for display
        location_data = location or media_location
        location_str = "NA"
        if location_data:
            if hasattr(location_data, 'patient_address'):
                location_str = location_data.patient_address or 'NA'
            else:
                location_str = location_data.get('patient_address', 'NA')
        
        # Process recordings from WebRTC API
        for recording in recordings:
            # Handle both database objects and API response dictionaries
            if hasattr(recording, 'id'):
                rec_id = recording.id
                filename = recording.filename if hasattr(recording, 'filename') else "NA"
                duration = recording.duration_sec if hasattr(recording, 'duration_sec') else "NA"
                mime_type = recording.mime_type if hasattr(recording, 'mime_type') else "NA"
                file_size = recording.file_size_bytes if hasattr(recording, 'file_size_bytes') else "NA"
                recording_type = "database_recording"
                download_url = recording.view_url if hasattr(recording, 'view_url') else recording.s3_url if hasattr(recording, 's3_url') else None
            else:
                rec_id = recording.get('id', 'NA')
                filename = recording.get('filename', 'NA')
                duration = recording.get('duration_sec', 'NA')
                mime_type = recording.get('mime_type', 'NA')
                file_size = recording.get('file_size_bytes', 'NA')
                recording_type = recording.get('recording_type', 'unknown')
                download_url = recording.get('download_url') or recording.get('view_url') or recording.get('s3_url')
            
            # Format file size
            size_str = f"{file_size} bytes" if isinstance(file_size, int) else str(file_size)
            
            # Details text with location
            details_text = f"Duration: {duration}s<br/>Type: {mime_type}<br/>Size: {size_str}<br/>Location: {location_str}"
            
            # Download link with URL
            if download_url:
                full_download_url = full_url(download_url, base_url)
                # Show download link + actual URL
                download_link = Paragraph(
                    f'<link href="{full_download_url}" color="#007bff"><b><u>Download Video</u></b></link><br/>'
                    f'<font size="7">{full_download_url[:50]}...</font>',
                    url_style
                )
            else:
                download_link = Paragraph("NA", table_body_style)
            
            media_table_data.append([
                Paragraph(f'<b>Recording</b><br/>ID: {rec_id}', table_body_style),
                Paragraph(str(filename), table_body_style),
                Paragraph(details_text, table_body_style),
                download_link,
                Paragraph(location_str, table_body_style)
            ])
        
        # Media recordings
        for media_recording in media_recordings:
            rec_id = media_recording.id
            rec_url = media_recording.recording_url if media_recording.recording_url else "NA"
            
            # Download link with URL
            if rec_url != "NA":
                download_link = Paragraph(
                    f'<link href="{rec_url}" color="#007bff"><b><u>Download Video</u></b></link><br/>'
                    f'<font size="7">{rec_url[:50]}...</font>',
                    url_style
                )
            else:
                download_link = Paragraph("NA", table_body_style)
            
            media_table_data.append([
                Paragraph(f'<b>Media Recording</b><br/>ID: {rec_id}', table_body_style),
                Paragraph("Media Recording", table_body_style),
                Paragraph(f"Recorded: {media_recording.created_at}<br/>Location: {location_str}", table_body_style),
                download_link,
                Paragraph(location_str, table_body_style)
            ])
        
        # Process images from WebRTC API
        for img in images:
            # Handle both database objects and API response dictionaries
            if hasattr(img, 'id'):
                img_id = img.id
                filename = img.filename if hasattr(img, 'filename') else "NA"
                image_type = img.image_type if hasattr(img, 'image_type') else "NA"
                user_name = img.user_name if hasattr(img, 'user_name') else "NA"
                captured_at = img.captured_at if hasattr(img, 'captured_at') else "NA"
                # Check download_url first, then view_url
                download_url = (img.download_url if hasattr(img, 'download_url') and img.download_url else None) or (img.view_url if hasattr(img, 'view_url') else None)
            else:
                img_id = img.get('id', 'NA')
                filename = img.get('filename', 'NA')
                image_type = img.get('image_type', 'NA')
                user_name = img.get('user_name', 'NA')
                captured_at = img.get('captured_at', 'NA')
                download_url = img.get('download_url') or img.get('view_url')
            
            # Details text with location
            details_text = f"Type: {image_type}<br/>User: {user_name}<br/>Captured: {captured_at}<br/>Location: {location_str}"
            
            # Download link with URL
            if download_url:
                full_download_url = full_url(download_url, base_url)
                download_link = Paragraph(
                    f'<link href="{full_download_url}" color="#007bff"><b><u>Download Image</u></b></link><br/>'
                    f'<font size="7">{full_download_url[:50]}...</font>',
                    url_style
                )
            else:
                download_link = Paragraph("NA", table_body_style)
            
            media_table_data.append([
                Paragraph(f'<b>Image</b><br/>ID: {img_id}', table_body_style),
                Paragraph(str(filename), table_body_style),
                Paragraph(details_text, table_body_style),
                download_link,
                Paragraph(location_str, table_body_style)
            ])
        
        # Media images
        for media_img in media_images:
            img_id = media_img.id
            img_url = media_img.image_url if media_img.image_url else "NA"
            
            # Download link with URL
            if img_url != "NA":
                download_link = Paragraph(
                    f'<link href="{img_url}" color="#007bff"><b><u>Download Image</u></b></link><br/>'
                    f'<font size="7">{img_url[:50]}...</font>',
                    url_style
                )
            else:
                download_link = Paragraph("NA", table_body_style)
            
            media_table_data.append([
                Paragraph(f'<b>Media Image</b><br/>ID: {img_id}', table_body_style),
                Paragraph("Media Image", table_body_style),
                Paragraph(f"Captured: {media_img.created_at}<br/>Location: {location_str}", table_body_style),
                download_link,
                Paragraph(location_str, table_body_style)
            ])
        
        # Create the comprehensive table
        if len(media_table_data) > 1:  # More than just header
            media_table = Table(media_table_data, colWidths=[1.2*inch, 1.8*inch, 2*inch, 1.5*inch, 1.5*inch])
            media_table_style = TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5f88')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')])
            ])
            media_table.setStyle(media_table_style)
            elements.append(media_table)
            elements.append(Spacer(1, 12))
        
        # --- Show Image Previews with Location ---
        if images or media_images:
            elements.append(PageBreak())
            elements.append(Paragraph("Image Previews with Location", section_style))
            elements.append(Spacer(1, 10))
            
            # Display images from WebRTC API
            for img in images:
                # Handle both database objects and API response dictionaries
                if hasattr(img, 'id'):
                    img_id = img.id
                    filename = img.filename if hasattr(img, 'filename') else "NA"
                    image_type = img.image_type if hasattr(img, 'image_type') else "NA"
                    user_name = img.user_name if hasattr(img, 'user_name') else "NA"
                    captured_at = img.captured_at if hasattr(img, 'captured_at') else "NA"
                    # Check download_url first for download, then view_url for display
                    download_url = (img.download_url if hasattr(img, 'download_url') and img.download_url else None) or (img.view_url if hasattr(img, 'view_url') else None)
                    view_url = img.view_url if hasattr(img, 'view_url') else download_url
                else:
                    img_id = img.get('id', 'NA')
                    filename = img.get('filename', 'NA')
                    image_type = img.get('image_type', 'NA')
                    user_name = img.get('user_name', 'NA')
                    captured_at = img.get('captured_at', 'NA')
                    download_url = img.get('download_url') or img.get('view_url')
                    view_url = img.get('view_url') or download_url
                
                # Create image info with location
                img_header = Paragraph(f'<b>Image ID: {img_id} - {filename}</b>', table_header_style)
                elements.append(img_header)
                elements.append(Spacer(1, 4))
                
                # Image details table with location
                img_details = [
                    ['Image Type', str(image_type)],
                    ['User', str(user_name)],
                    ['Captured At', str(captured_at)],
                    ['Location', location_str],
                ]
                
                # Add download URL if available
                if download_url:
                    full_download_url = full_url(download_url, base_url)
                    img_details.append(['Download URL', Paragraph(f'<link href="{full_download_url}" color="#007bff"><b>Download Image - {full_download_url}</b></link>', url_style)])
                
                elements.append(spaced_table(img_details, col_widths=[1.5*inch, 4.5*inch]))
                elements.append(Spacer(1, 6))
                
                # Try to fetch and display actual image
                if view_url:
                    full_view_url = full_url(view_url, base_url)
                    img_stream = fetch_image(full_view_url)
                    if img_stream:
                        try:
                            img_preview = Image(img_stream, width=4*inch, height=3*inch)
                            elements.append(img_preview)
                            elements.append(Spacer(1, 4))
                            
                            # Add location info below image
                            location_caption = Paragraph(
                                f'<i>Location: {location_str}</i>', 
                                ParagraphStyle("ImageCaption", parent=styles["Normal"], fontSize=9, textColor=colors.HexColor('#666666'), alignment=1)
                            )
                            elements.append(location_caption)
                        except Exception as e:
                            elements.append(Paragraph(f'[Image could not be loaded: {str(e)}]', table_body_style))
                    else:
                        elements.append(Paragraph('[Image preview not available]', table_body_style))
                
                elements.append(Spacer(1, 12))
            
            # Display media images
            for media_img in media_images:
                img_id = media_img.id
                img_url = media_img.image_url if media_img.image_url else None
                
                img_header = Paragraph(f'<b>Media Image ID: {img_id}</b>', table_header_style)
                elements.append(img_header)
                elements.append(Spacer(1, 4))
                
                img_details = [
                    ['Created At', str(media_img.created_at)],
                    ['Location', location_str],
                ]
                
                if img_url:
                    img_details.append(['Download URL', Paragraph(f'<link href="{img_url}" color="#007bff"><b>Download Image - {img_url}</b></link>', url_style)])
                
                elements.append(spaced_table(img_details, col_widths=[1.5*inch, 4.5*inch]))
                elements.append(Spacer(1, 6))
                
                # Try to fetch and display image
                if img_url:
                    img_stream = fetch_image(img_url)
                    if img_stream:
                        try:
                            img_preview = Image(img_stream, width=4*inch, height=3*inch)
                            elements.append(img_preview)
                            elements.append(Spacer(1, 4))
                            
                            # Add location info below image
                            location_caption = Paragraph(
                                f'<i>Location: {location_str}</i>', 
                                ParagraphStyle("ImageCaption", parent=styles["Normal"], fontSize=9, textColor=colors.HexColor('#666666'), alignment=1)
                            )
                            elements.append(location_caption)
                        except:
                            elements.append(Paragraph('[Image could not be loaded]', table_body_style))
                    else:
                        elements.append(Paragraph('[Image preview not available]', table_body_style))
                
                elements.append(Spacer(1, 12))
    
    # --- Signatures Section ---
    if media_signatures:
        elements.append(Paragraph("Digital Signatures", section_style))
        for sig in media_signatures:
            sig_info = [
                ['Signature ID', str(sig.id)],
                ['Signature URL', str(sig.signature_url) if sig.signature_url else "NA"],
                ['Created At', str(sig.created_at)],
            ]
            
            if sig.signature_url:
                full_url_str = full_url(sig.signature_url, base_url)
                sig_info.append(['URL', Paragraph(f'<link href="{full_url_str}" color="#007bff">{full_url_str}</link>', url_style)])
                
                # Try to fetch and display signature image
                sig_stream = fetch_image(full_url_str)
                if sig_stream:
                    try:
                        sig_img = Image(sig_stream, width=2*inch, height=0.75*inch)
                        elements.append(sig_img)
                    except:
                        pass  # Skip if image can't be displayed
            
            elements.append(spaced_table(sig_info))
            elements.append(Spacer(1, 4))

    # --- Detailed Location Data Section ---
    location_data = location or media_location
    if location_data:
        elements.append(Paragraph("Location Information", section_style))
        elements.append(Spacer(1, 8))
        
        # Handle missing or invalid location data gracefully
        try:
            # Handle both database objects and API response dictionaries
            if not isinstance(location_data, dict):
                # Database object
                patient_lat = location_data.patient_latitude
                patient_lng = location_data.patient_longitude
                patient_addr = location_data.patient_address or 'NA'
                patient_timestamp = location_data.patient_location_timestamp
                patient_accuracy = location_data.patient_location_accuracy
                doctor_lat = location_data.doctor_latitude if hasattr(location_data, 'doctor_latitude') else None
                doctor_lng = location_data.doctor_longitude if hasattr(location_data, 'doctor_longitude') else None
                doctor_addr = location_data.doctor_address if hasattr(location_data, 'doctor_address') else 'NA'
                doctor_timestamp = location_data.doctor_location_timestamp if hasattr(location_data, 'doctor_location_timestamp') else None
                distance_km = location_data.distance_km if hasattr(location_data, 'distance_km') else None
            else:
                # API response dictionary
                patient_lat = location_data.get('patient_latitude')
                patient_lng = location_data.get('patient_longitude')
                patient_addr = location_data.get('patient_address', 'NA')
                patient_timestamp = location_data.get('patient_location_timestamp')
                patient_accuracy = location_data.get('patient_location_accuracy')
                doctor_lat = location_data.get('doctor_latitude')
                doctor_lng = location_data.get('doctor_longitude')
                doctor_addr = location_data.get('doctor_address', 'NA')
                doctor_timestamp = location_data.get('doctor_location_timestamp')
                distance_km = location_data.get('distance_km')
        except Exception:
            # If any attribute is missing or error occurs, set all to NA or None
            patient_lat = None
            patient_lng = None
            patient_addr = 'NA'
            patient_timestamp = None
            patient_accuracy = None
            doctor_lat = None
            doctor_lng = None
            doctor_addr = 'NA'
            doctor_timestamp = None
            distance_km = None
        
        # Create location table with patient and doctor data
        location_table_data = []
        location_table_data.append([
            Paragraph('<b>Person</b>', table_header_style),
            Paragraph('<b>Coordinates</b>', table_header_style),
            Paragraph('<b>Address</b>', table_header_style),
            Paragraph('<b>Timestamp</b>', table_header_style),
            Paragraph('<b>Accuracy</b>', table_header_style)
        ])
        
        # Patient location row
        patient_coords = f"Lat: {patient_lat}, Lng: {patient_lng}" if patient_lat and patient_lng else "NA"
        location_table_data.append([
            Paragraph('<b>Patient</b>', table_body_style),
            Paragraph(patient_coords, table_body_style),
            Paragraph(patient_addr, table_body_style),
            Paragraph(str(patient_timestamp) if patient_timestamp else "NA", table_body_style),
            Paragraph(f"{patient_accuracy}m" if patient_accuracy else "NA", table_body_style)
        ])
        
        # Doctor location row (if available)
        if doctor_lat and doctor_lng:
            doctor_coords = f"Lat: {doctor_lat}, Lng: {doctor_lng}"
            location_table_data.append([
                Paragraph('<b>Doctor</b>', table_body_style),
                Paragraph(doctor_coords, table_body_style),
                Paragraph(doctor_addr, table_body_style),
                Paragraph(str(doctor_timestamp) if doctor_timestamp else "NA", table_body_style),
                Paragraph("NA", table_body_style)
            ])
        
        # Create location table
        location_table = Table(location_table_data, colWidths=[1*inch, 2*inch, 2.5*inch, 1.5*inch, 1*inch])
        location_table_style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5f88')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')])
        ])
        location_table.setStyle(location_table_style)
        elements.append(location_table)
        
        # Distance information if available
        if distance_km:
            elements.append(Spacer(1, 8))
            distance_info = [
                ['Distance Between Patient and Doctor', f"{distance_km} km"]
            ]
            elements.append(spaced_table(distance_info))
        
        # Add Google Maps image if coordinates and API key are available
        elements.append(Spacer(1, 10))
        if patient_lat and patient_lng and google_api_key:
            map_img_stream = google_map_image(patient_lat, patient_lng, google_api_key)
            if map_img_stream:
                try:
                    map_img = Image(map_img_stream, width=4*inch, height=2.5*inch)
                    elements.append(Paragraph("Patient Location Map", table_header_style))
                    elements.append(Spacer(1, 4))
                    elements.append(map_img)
                except:
                    pass  # Skip if map image can't be displayed
        elements.append(Spacer(1, 10))

    doc.build(elements)
    buffer.seek(0)
    return buffer


async def generate_pdf_for_claim(
    session: AsyncSession,
    claim_number: str,
    google_api_key: Optional[str] = None,
    base_url: str = ""
) -> BytesIO:
    """Main function to generate PDF for a claim"""
    
    # Fetch all data from database
    claim_data = await fetch_claim_data_from_db(session, claim_number)
    
    # Generate PDF
    pdf_buffer = generate_claim_verification_report_from_db(
        claim_data, 
        google_api_key=google_api_key,
        base_url=base_url
    )
    
    return pdf_buffer


def generate_webrtc_claim_pdf(
    claim_data: Dict[str, Any],
    google_api_key: Optional[str] = None,
    base_url: str = ""
) -> BytesIO:
    """Generate PDF for WebRTC claim data with table format and map"""
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        spaceAfter=30,
        alignment=1  # Center alignment
    )
    
    header_style = ParagraphStyle(
        'CustomHeader',
        parent=styles['Heading2'],
        fontSize=12,
        spaceAfter=12,
        textColor=colors.darkblue
    )
    
    # Title
    elements.append(Paragraph("Claim Verification Report", title_style))
    elements.append(Spacer(1, 20))
    
    # Basic Claim Information
    elements.append(Paragraph("Basic Claim Information", header_style))
    
    claim_info = claim_data.get('claim_data', {})
    basic_claim_data = [
        ['Field', 'Value'],
        ['Claim Number', claim_info.get('claim_number', 'N/A')],
        ['Claim ID', str(claim_info.get('id', 'N/A'))],
        ['Patient Mobile', claim_info.get('patient_mobile', 'N/A')],
        ['Hospital City', claim_info.get('hospital_city', 'N/A')],
        ['Hospital State', claim_info.get('hospital_state', 'N/A')],
        ['Language', claim_info.get('language', 'N/A')],
        ['Status', claim_info.get('status', 'N/A')],
        ['Created At', str(claim_info.get('created_at', 'N/A'))]
    ]
    
    basic_table = Table(basic_claim_data, colWidths=[2*inch, 3*inch])
    basic_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')])
    ]))
    elements.append(basic_table)
    elements.append(Spacer(1, 15))
    
    # Patient Information Section
    if any(claim_info.get(field) for field in ['patient_name', 'age', 'mobile_number', 'patient_relationship']):
        elements.append(Paragraph("Patient Information", header_style))
        
        patient_data = [
            ['Field', 'Value'],
            ['Patient Name', claim_info.get('patient_name', 'N/A')],
            ['Age', str(claim_info.get('age', 'N/A'))],
            ['Mobile Number', claim_info.get('mobile_number', 'N/A')],
            ['Relationship to Insured', claim_info.get('patient_relationship', 'N/A')],
            ['Date of Joining', str(claim_info.get('doj', 'N/A'))]
        ]
        
        patient_table = Table(patient_data, colWidths=[2*inch, 3*inch])
        patient_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f8ff')])
        ]))
        elements.append(patient_table)
        elements.append(Spacer(1, 15))
    
    # Insurance Information Section
    if any(claim_info.get(field) for field in ['insured_name', 'product', 'policy_type']):
        elements.append(Paragraph("Insurance Information", header_style))
        
        insurance_data = [
            ['Field', 'Value'],
            ['Insured Name', claim_info.get('insured_name', 'N/A')],
            ['Product', claim_info.get('product', 'N/A')],
            ['Policy Type', claim_info.get('policy_type', 'N/A')],
            ['Employment Details', claim_info.get('employment_details', 'N/A')],
            ['Other Health Insurance', claim_info.get('other_health_insurance', 'N/A')]
        ]
        
        insurance_table = Table(insurance_data, colWidths=[2*inch, 3*inch])
        insurance_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgreen),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0fff0')])
        ]))
        elements.append(insurance_table)
        elements.append(Spacer(1, 15))
    
    # Hospital Information Section
    if any(claim_info.get(field) for field in ['hospital_name', 'hospital_location', 'date_of_admission', 'date_of_discharge']):
        elements.append(Paragraph("Hospital Information", header_style))
        
        hospital_data = [
            ['Field', 'Value'],
            ['Hospital Name', claim_info.get('hospital_name', 'N/A')],
            ['Hospital Location', claim_info.get('hospital_location', 'N/A')],
            ['Date of Admission', str(claim_info.get('date_of_admission', 'N/A'))],
            ['Date of Discharge', str(claim_info.get('date_of_discharge', 'N/A'))],
            ['Room Type', claim_info.get('room_type', 'N/A')],
            ['ICU Stay', claim_info.get('icu_stay', 'N/A')],
            ['Treating Doctor', claim_info.get('treating_doctor', 'N/A')]
        ]
        
        hospital_table = Table(hospital_data, colWidths=[2*inch, 3*inch])
        hospital_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightyellow),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fffacd')])
        ]))
        elements.append(hospital_table)
        elements.append(Spacer(1, 15))
    
    # Medical Information Section
    if any(claim_info.get(field) for field in ['diagnosis', 'tests_done', 'treatments_given']):
        elements.append(Paragraph("Medical Information", header_style))
        
        medical_data = [
            ['Field', 'Value'],
            ['Diagnosis', claim_info.get('diagnosis', 'N/A')],
            ['Tests Done', claim_info.get('tests_done', 'N/A')],
            ['Treatments Given', claim_info.get('treatments_given', 'N/A')],
            ['Previous Treatment', claim_info.get('previous_treatment', 'N/A')],
            ['Past Hospitalizations', claim_info.get('past_hospitalizations', 'N/A')],
            ['Past Surgery', claim_info.get('past_surgery', 'N/A')],
            ['COVID Vaccination', claim_info.get('covid_vaccination', 'N/A')],
            ['Social Habits', claim_info.get('social_habits', 'N/A')]
        ]
        
        medical_table = Table(medical_data, colWidths=[2*inch, 3*inch])
        medical_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightcoral),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ffe4e1')])
        ]))
        elements.append(medical_table)
        elements.append(Spacer(1, 15))
    
    # Verification Details Section
    if any(claim_info.get(field) for field in ['patient_seen_on_call', 'iv_line_active', 'patient_joined_on_time']):
        elements.append(Paragraph("Verification Details", header_style))
        
        verification_data = [
            ['Field', 'Value'],
            ['Patient Seen on Call', claim_info.get('patient_seen_on_call', 'N/A')],
            ['IV Line Active', claim_info.get('iv_line_active', 'N/A')],
            ['Patient Joined on Time', claim_info.get('patient_joined_on_time', 'N/A')],
            ['Advance Paid', claim_info.get('advance_paid', 'N/A')],
            ['Current Status', claim_info.get('current_status', 'N/A')],
            ['Final Assessment', claim_info.get('final_assessment', 'N/A')],
            ['Conclusion Type', claim_info.get('conclusion_type', 'N/A')]
        ]
        
        verification_table = Table(verification_data, colWidths=[2*inch, 3*inch])
        verification_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgray),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')])
        ]))
        elements.append(verification_table)
        elements.append(Spacer(1, 15))
    
    # Informer and Statement Section
    if any(claim_info.get(field) for field in ['informer_name', 'informer_relation', 'patient_statement']):
        elements.append(Paragraph("Informer & Statement Details", header_style))
        
        informer_data = [
            ['Field', 'Value'],
            ['Informer Name', claim_info.get('informer_name', 'N/A')],
            ['Informer Relation', claim_info.get('informer_relation', 'N/A')],
            ['Patient Statement', claim_info.get('patient_statement', 'N/A')],
            ['Claim History', claim_info.get('claim_history', 'N/A')]
        ]
        
        informer_table = Table(informer_data, colWidths=[2*inch, 3*inch])
        informer_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.plum),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0e6ff')])
        ]))
        elements.append(informer_table)
        elements.append(Spacer(1, 20))
    
    # Images Table
    images = claim_data.get('images', [])
    if images:
        elements.append(Paragraph("Captured Images", header_style))
        
        image_table_data = [['ID', 'User', 'Download Link']]
        for img in images:
            download_url = img.get('download_url', 'N/A')
            # Make the download URL clickable if it's not 'N/A'
            if download_url != 'N/A' and download_url:
                # For PDF, we'll show the URL as text (clickable in some PDF viewers)
                download_link = f"Download: {download_url}"
            else:
                download_link = 'N/A'
                
            image_table_data.append([
                str(img.get('id', 'N/A')),
                img.get('user_name', 'N/A'),
                download_link
            ])
        
        image_table = Table(image_table_data, colWidths=[0.5*inch, 1*inch, 4.5*inch])
        image_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ('WORDWRAP', (2, 0), (2, -1), 'LTR'),  # Enable word wrapping for download link column
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6)
        ]))
        elements.append(image_table)
        elements.append(Spacer(1, 20))
    
    # Recordings Table
    recordings = claim_data.get('recordings', [])
    if recordings:
        elements.append(Paragraph("Recordings", header_style))
        
        recording_table_data = [['ID', 'User', 'Download Link']]
        for rec in recordings:
            download_url = rec.get('download_url', 'N/A')
            # Make the download URL clickable if it's not 'N/A'
            if download_url != 'N/A' and download_url:
                # For PDF, we'll show the URL as text (clickable in some PDF viewers)
                download_link = f"Download: {download_url}"
            else:
                download_link = 'N/A'
                
            recording_table_data.append([
                str(rec.get('id', 'N/A')),
                rec.get('user_name', 'N/A'),
                download_link
            ])
        
        recording_table = Table(recording_table_data, colWidths=[0.5*inch, 1*inch, 4.5*inch])
        recording_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ('WORDWRAP', (2, 0), (2, -1), 'LTR'),  # Enable word wrapping for download link column
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6)
        ]))
        elements.append(recording_table)
        elements.append(Spacer(1, 20))
    
    # Location Information and Map
    location = claim_data.get('location')
    if location:
        elements.append(Paragraph("Location Information", header_style))
        
        location_table_data = [
            ['Field', 'Value'],
            ['Patient Address', location.get('patient_address', 'N/A')],
            ['Patient Latitude', str(location.get('patient_latitude', 'N/A'))],
            ['Patient Longitude', str(location.get('patient_longitude', 'N/A'))],
            ['Doctor Address', location.get('doctor_address', 'N/A')],
            ['Doctor Latitude', str(location.get('doctor_latitude', 'N/A'))],
            ['Doctor Longitude', str(location.get('doctor_longitude', 'N/A'))],
            ['Distance (km)', str(location.get('distance_km', 'N/A'))],
            ['Status', location.get('status', 'N/A')]
        ]
        
        location_table = Table(location_table_data, colWidths=[2*inch, 3*inch])
        location_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')])
        ]))
        elements.append(location_table)
        
        # Add Google Maps image if coordinates and API key are available
        elements.append(Spacer(1, 15))
        patient_lat = location.get('patient_latitude')
        patient_lng = location.get('patient_longitude')
        
        if patient_lat and patient_lng and google_api_key:
            elements.append(Paragraph("Patient Location Map", header_style))
            map_img_stream = google_map_image(patient_lat, patient_lng, google_api_key)
            if map_img_stream:
                try:
                    map_img = Image(map_img_stream, width=5*inch, height=3*inch)
                    elements.append(map_img)
                except:
                    elements.append(Paragraph("Map image could not be displayed", styles['Normal']))
    
    # Summary
    elements.append(Spacer(1, 20))
    elements.append(Paragraph("Summary", header_style))
    
    summary_data = [
        ['Total Images', str(len(images))],
        ['Total Recordings', str(len(recordings))],
        ['Has Location Data', 'Yes' if location else 'No'],
        ['Generated At', datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
    ]
    
    summary_table = Table(summary_data, colWidths=[2*inch, 3*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f8ff')])
    ]))
    elements.append(summary_table)
    
    doc.build(elements)
    buffer.seek(0)
    return buffer
