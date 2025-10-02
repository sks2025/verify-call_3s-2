from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
import os
from io import BytesIO

from app.db.session import get_session
from app.services.pdf_generator import generate_pdf_for_claim
from app.core.config import settings

router = APIRouter(prefix="/pdf", tags=["pdf"])

@router.get("/claim/{claim_number}/report")
async def preview_claim_report_pdf(
    claim_number: str,
    session: AsyncSession = Depends(get_session),
    include_images: bool = True,
    include_maps: bool = True
):
    """
    Preview comprehensive PDF report for a claim (inline display)
    
    Args:
        claim_number: The claim number to generate report for
        include_images: Whether to include images in the PDF
        include_maps: Whether to include Google Maps in the PDF
    
    Returns:
        PDF file as streaming response for inline display
    """
    try:
        # Get Google Maps API key from environment
        google_api_key = os.getenv("GOOGLE_MAPS_API_KEY", "AIzaSyBjCExT250iDt5eihZ9k3S-MDY234jWeoI")
        
        # Base URL for file access
        base_url = os.getenv("BASE_URL", "http://localhost:5000")
        
        # Generate PDF
        pdf_buffer = await generate_pdf_for_claim(
            session=session,
            claim_number=claim_number,
            google_api_key=google_api_key if include_maps else None,
            base_url=base_url
        )
        
        # Prepare response for inline display (preview)
        pdf_buffer.seek(0)
        
        return StreamingResponse(
            BytesIO(pdf_buffer.read()),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"inline; filename=claim_report_{claim_number}.pdf",
                "Content-Type": "application/pdf"
            }
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating PDF: {str(e)}"
        )

@router.get("/claim/{claim_number}")
async def download_claim_report_pdf(
    claim_number: str,
    session: AsyncSession = Depends(get_session),
    include_images: bool = True,
    include_maps: bool = True
):
    """
    Download comprehensive PDF report for a claim (force download)
    
    Args:
        claim_number: The claim number to generate report for
        include_images: Whether to include images in the PDF
        include_maps: Whether to include Google Maps in the PDF
    
    Returns:
        PDF file as attachment download
    """
    try:
        # Get Google Maps API key from environment
        google_api_key = os.getenv("GOOGLE_MAPS_API_KEY", "AIzaSyBjCExT250iDt5eihZ9k3S-MDY234jWeoI")
        
        # Base URL for file access
        base_url = os.getenv("BASE_URL", "http://localhost:5000")
        
        # Generate PDF
        pdf_buffer = await generate_pdf_for_claim(
            session=session,
            claim_number=claim_number,
            google_api_key=google_api_key if include_maps else None,
            base_url=base_url
        )
        
        # Prepare response for download
        pdf_buffer.seek(0)
        
        return StreamingResponse(
            BytesIO(pdf_buffer.read()),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=claim_report_{claim_number}.pdf",
                "Content-Type": "application/pdf"
            }
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating PDF: {str(e)}"
        )

@router.get("/claim/{claim_number}/simple")
async def generate_simple_claim_pdf(
    claim_number: str,
    session: AsyncSession = Depends(get_session)
):
    """
    Generate simple PDF summary for a claim
    
    Args:
        claim_number: The claim number to generate summary for
    
    Returns:
        Simple PDF file as streaming response
    """
    try:
        # Get Google Maps API key from environment
        google_api_key = os.getenv("GOOGLE_MAPS_API_KEY", "AIzaSyBjCExT250iDt5eihZ9k3S-MDY234jWeoI")
        
        # Base URL for file access
        base_url = os.getenv("BASE_URL", "http://localhost:5000")
        
        # Generate PDF (same function, but could be modified for simpler output)
        pdf_buffer = await generate_pdf_for_claim(
            session=session,
            claim_number=claim_number,
            google_api_key=google_api_key,
            base_url=base_url
        )
        
        # Prepare response
        pdf_buffer.seek(0)
        
        return StreamingResponse(
            BytesIO(pdf_buffer.read()),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=claim_summary_{claim_number}.pdf",
                "Content-Type": "application/pdf"
            }
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating PDF: {str(e)}"
        )

@router.get("/claim/{claim_number}/preview")
async def preview_claim_data(
    claim_number: str,
    session: AsyncSession = Depends(get_session)
):
    """
    Preview claim data that will be included in PDF (JSON format)
    
    Args:
        claim_number: The claim number to preview data for
    
    Returns:
        JSON data that will be included in PDF
    """
    try:
        from app.services.pdf_generator import fetch_claim_data_from_db
        
        # Base URL for download links
        base_url = os.getenv("BASE_URL", "http://localhost:5000")
        
        # Fetch claim data (same logic as webrtc.py)
        claim_data = await fetch_claim_data_from_db(session, claim_number)
        
        # Convert to JSON-serializable format
        result = {}
        
        # Claim basic info
        if claim_data.get("claim"):
            claim = claim_data["claim"]
            result["claim"] = {
                "id": claim.id,
                "claim_number": claim.claim_number,
                "patient_mobile": claim.patient_mobile,
                "hospital_city": claim.hospital_city,
                "hospital_state": claim.hospital_state,
                "language": claim.language,
                "status": claim.status,
                "created_at": claim.created_at.isoformat() if claim.created_at else None
            }
        
        # Claim details
        if claim_data.get("claim_details"):
            details = claim_data["claim_details"]
            result["claim_details"] = {
                "patient_name": details.patient_name,
                "age": details.age,
                "hospital_name": details.hospital_name,
                "diagnosis": details.diagnosis,
                "treating_doctor": details.treating_doctor,
                "final_assessment": details.final_assessment,
                "conclusion_type": details.conclusion_type
            }
        
        # Location data
        if claim_data.get("location"):
            location = claim_data["location"]
            # Handle both database objects and API response dictionaries
            if not isinstance(location, dict):
                # Database object
                result["location"] = {
                    "patient_latitude": location.patient_latitude,
                    "patient_longitude": location.patient_longitude,
                    "patient_address": location.patient_address,
                    "patient_location_accuracy": location.patient_location_accuracy
                }
            else:
                # API response dictionary
                result["location"] = {
                    "patient_latitude": location.get("patient_latitude"),
                    "patient_longitude": location.get("patient_longitude"),
                    "patient_address": location.get("patient_address", "N/A"),
                    "patient_location_accuracy": location.get("patient_location_accuracy")
                }
        elif claim_data.get("media_location"):
            media_location = claim_data["media_location"]
            result["location"] = {
                "patient_latitude": media_location.latitude,
                "patient_longitude": media_location.longitude,
                "patient_address": "N/A",
                "patient_location_accuracy": media_location.accuracy
            }
        
        # Media counts (recordings are already combined in fetch function)
        result["media_summary"] = {
            "recordings_count": len(claim_data.get("recordings", [])),
            "images_count": len(claim_data.get("images", [])),
            "meetings_count": len(claim_data.get("meetings", []))
        }
        
        return result
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching claim data: {str(e)}"
        )

@router.get("/health")
async def pdf_service_health():
    """
    Health check for PDF service
    """
    google_api_key = os.getenv("GOOGLE_MAPS_API_KEY", "AIzaSyBjCExT250iDt5eihZ9k3S-MDY234jWeoI")
    
    return {
        "status": "healthy",
        "google_maps_api_configured": bool(google_api_key),
        "service": "PDF Generation Service",
        "endpoints": [
            "/pdf/claim/{claim_number}/report - Preview claim report PDF (inline display)",
            "/pdf/claim/{claim_number} - Download claim report PDF (attachment)",
            "/pdf/claim/{claim_number}/simple - Simple claim summary PDF", 
            "/pdf/claim/{claim_number}/preview - Preview claim data as JSON",
            "/pdf/health - Service health check"
        ]
    }