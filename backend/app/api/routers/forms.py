from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import insert, select
from typing import Dict, Any
from pydantic import BaseModel, EmailStr

from app.db.session import get_session
from app.db import models
from app.db.schemas import FormIn, FormOut, EmailRequest
from app.services.pdf import generate_submissions_pdf
from app.services.emailer import send_email_with_attachment
from app.services.backend_pdf import generate_claim_verification_report_from_db
from app.services.s3 import upload_fileobj_to_s3
from fastapi.responses import StreamingResponse
import io

router = APIRouter(prefix="/forms", tags=["forms"])

# Additional schemas for report generation
class ReportGenerationRequest(BaseModel):
    claim_id: int
    recipient_email: EmailStr
    form_data: Dict[str, Any] = {}

class FormSubmissionRequest(BaseModel):
    session_id: str
    full_name: str
    email: str = ""  # Changed from EmailStr to str to allow empty values
    phone: str
    policy_number: str = ""
    message: str = ""

@router.post("", status_code=201)
async def create_form(payload: FormIn, session: AsyncSession = Depends(get_session)):
    stmt = insert(models.FormSubmission).values(
        full_name=payload.full_name,
        email=payload.email,
        notes=payload.notes,
        latitude=payload.latitude,
        longitude=payload.longitude,
        geo_accuracy_m=payload.geo_accuracy_m,
    ).returning(models.FormSubmission.id)
    res = await session.execute(stmt)
    new_id = res.scalar_one()
    await session.commit()
    return {"ok": True, "id": new_id}

@router.get("", response_model=list[FormOut])
async def list_forms(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(models.FormSubmission).order_by(models.FormSubmission.id))
    items = result.scalars().all()
    return items

@router.get("/pdf")
async def download_pdf(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(models.FormSubmission))
    items = result.scalars().all()
    data = [
        {
            "id": x.id,
            "full_name": x.full_name,
            "email": x.email,
            "notes": x.notes,
            "latitude": x.latitude,
            "longitude": x.longitude,
            "geo_accuracy_m": x.geo_accuracy_m,
            "captured_at": x.captured_at.isoformat(),
        }
        for x in items
    ]
    pdf_buf = generate_submissions_pdf(data)
    return StreamingResponse(pdf_buf, media_type="application/pdf",
                             headers={"Content-Disposition":"attachment; filename=submissions.pdf"})

@router.post("/send-email")
async def send_email(body: EmailRequest | None = None, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(models.FormSubmission))
    items = result.scalars().all()
    data = [
        {
            "id": x.id,
            "full_name": x.full_name,
            "email": x.email,
            "notes": x.notes,
            "latitude": x.latitude,
            "longitude": x.longitude,
            "geo_accuracy_m": x.geo_accuracy_m,
            "captured_at": x.captured_at.isoformat(),
        }
        for x in items
    ]
    pdf_buf = generate_submissions_pdf(data)
    send_email_with_attachment(
        subject="Form Submissions Report",
        body="Please find the attached report.",
        pdf_bytes=pdf_buf.read(),
        filename="submissions.pdf",
        to_override=body.to if body and body.to else None
    )
    return {"ok": True}

@router.post("/submit")
async def submit_form_data(
    form_data: FormSubmissionRequest,
    session: AsyncSession = Depends(get_session)
):
    """Submit form data and link it to a meeting session"""
    
    # Find the meeting by session_id
    result = await session.execute(
        select(models.Meeting).where(models.Meeting.session_id == form_data.session_id)
    )
    meeting = result.scalar_one_or_none()
    
    if not meeting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meeting session not found"
        )
    
    # Create form submission
    stmt = insert(models.FormSubmission).values(
        full_name=form_data.full_name,
        email=form_data.email,
        notes=f"Phone: {form_data.phone}\nPolicy: {form_data.policy_number}\nMessage: {form_data.message}",
        claim_id=meeting.claim_id
    ).returning(models.FormSubmission.id)
    
    result = await session.execute(stmt)
    form_id = result.scalar_one()
    await session.commit()
    
    return {
        "success": True,
        "form_id": form_id,
        "session_id": form_data.session_id,
        "message": "Form data submitted successfully"
    }

@router.get("/preview-pdf/{claim_number}")
async def preview_pdf(
    claim_number: str,
    session: AsyncSession = Depends(get_session)
):
    """Generate and return PDF for preview"""

    try:
        # Get claim data by claim_number
        claim_result = await session.execute(
            select(models.Claim).where(models.Claim.claim_number == claim_number)
        )
        claim = claim_result.scalar_one_or_none()

        if not claim:
            raise HTTPException(status_code=404, detail="Claim not found")

        # Get claim details (get the latest one if multiple exist)
        claim_detail_result = await session.execute(
            select(models.ClaimDetails).where(models.ClaimDetails.claim_number == claim.claim_number)
            .order_by(models.ClaimDetails.created_at.desc())
            .limit(1)
        )
        claim_detail = claim_detail_result.scalar_one_or_none()

        if not claim_detail:
            # Debug: Check if claim exists and list all claim details
            all_details_result = await session.execute(select(models.ClaimDetails))
            all_details = all_details_result.scalars().all()
            print(f"DEBUG: Claim {claim_number} exists: {claim is not None}")
            print(f"DEBUG: All claim details in DB: {[(d.id, d.claim_number) for d in all_details]}")
            raise HTTPException(status_code=404, detail=f"Claim details not found for claim_number {claim_number}")

        # Get meeting data (get the latest one if multiple exist)
        meeting_result = await session.execute(
            select(models.Meeting).where(models.Meeting.claim_id == claim.id).order_by(models.Meeting.created_at.desc()).limit(1)
        )
        meeting = meeting_result.scalar_one_or_none()

        # Get recording data (get the latest one if multiple exist)
        recording = None
        if meeting:
            recording_result = await session.execute(
                select(models.Recording).where(models.Recording.meeting_id == meeting.id).order_by(models.Recording.created_at.desc()).limit(1)
            )
            recording = recording_result.scalar_one_or_none()

        # Get media data
        recordings_result = await session.execute(
            select(models.MediaRecordings).where(models.MediaRecordings.claim_number == claim_number)
        )
        recordings_data = recordings_result.scalars().all()

        signatures_result = await session.execute(
            select(models.MediaSignatures).where(models.MediaSignatures.claim_number == claim_number)
        )
        signatures_data = signatures_result.scalars().all()

        images_result = await session.execute(
            select(models.MediaImages).where(models.MediaImages.claim_number == claim_number)
        )
        images_data = images_result.scalars().all()

        location_result = await session.execute(
            select(models.MediaLocationData).where(models.MediaLocationData.claim_number == claim_number)
            .order_by(models.MediaLocationData.captured_at.desc()).limit(1)
        )
        location_data = location_result.scalar_one_or_none()

        # Convert to dicts
        claim_data = {
            'id': claim.id,
            'claim_number': claim.claim_number,
            'patient_mobile': claim.patient_mobile,
            'hospital_city': claim.hospital_city,
            'hospital_state': claim.hospital_state,
            'language': claim.language,
            'status': claim.status,
            'created_at': claim.created_at.strftime('%Y-%m-%d %H:%M:%S') if claim.created_at else 'N/A'
        }

        claim_detail_data = {
            'id': claim_detail.id,
            'claim_number': claim_detail.claim_number,
            'patient_name': claim_detail.patient_name,
            'doj': claim_detail.doj.strftime('%Y-%m-%d') if claim_detail.doj else None,
            'relationship': claim_detail.patient_relationship,
            'mobile_number': claim_detail.mobile_number,
            'insured_name': claim_detail.insured_name,
            'product': claim_detail.product,
            'hospital_name': claim_detail.hospital_name,
            'hospital_location': claim_detail.hospital_location,
            'age': claim_detail.age,
            'diagnosis': claim_detail.diagnosis,
            'date_of_admission': claim_detail.date_of_admission.strftime('%Y-%m-%d') if claim_detail.date_of_admission else None,
            'date_of_discharge': claim_detail.date_of_discharge.strftime('%Y-%m-%d') if claim_detail.date_of_discharge else None,
            'policy_type': claim_detail.policy_type,
            'employment_details': claim_detail.employment_details,
            'informer_name': claim_detail.informer_name,
            'informer_relation': claim_detail.informer_relation,
            'patient_statement': claim_detail.patient_statement,
            'current_status': claim_detail.current_status,
            'claim_history': claim_detail.claim_history,
            'other_health_insurance': claim_detail.other_health_insurance,
            'treating_doctor': claim_detail.treating_doctor,
            'advance_paid': claim_detail.advance_paid,
            'room_type': claim_detail.room_type,
            'icu_stay': claim_detail.icu_stay,
            'tests_done': claim_detail.tests_done,
            'treatments_given': claim_detail.treatments_given,
            'previous_treatment': claim_detail.previous_treatment,
            'past_hospitalizations': claim_detail.past_hospitalizations,
            'past_surgery': claim_detail.past_surgery,
            'covid_vaccination': claim_detail.covid_vaccination,
            'social_habits': claim_detail.social_habits,
            'patient_seen_on_call': claim_detail.patient_seen_on_call,
            'iv_line_active': claim_detail.iv_line_active,
            'patient_joined_on_time': claim_detail.patient_joined_on_time,
            'final_assessment': claim_detail.final_assessment,
            'conclusion_type': claim_detail.conclusion_type,
            'case_received_date': claim_detail.case_received_date.strftime('%Y-%m-%d') if claim_detail.case_received_date else None,
            'vi_completed_date': claim_detail.vi_completed_date.strftime('%Y-%m-%d') if claim_detail.vi_completed_date else None,
            'investigating_doctor': claim_detail.investigating_doctor,
            'match_score': claim_detail.match_score,
            'geo_location': claim_detail.geo_location,
            'aadhar_url': claim_detail.aadhar_url,
            'created_at': claim_detail.created_at.strftime('%Y-%m-%d %H:%M:%S') if claim_detail.created_at else 'N/A'
        }

        meeting_data = {
            'id': meeting.id if meeting else None,
            'session_id': meeting.session_id if meeting else 'N/A',
            'room_name': meeting.room_name if meeting else 'N/A',
            'patient_name': meeting.patient_name if meeting else 'N/A',
            'procedure': meeting.procedure if meeting else 'N/A',
            'status': meeting.status if meeting else 'N/A',
            'created_at': meeting.created_at.strftime('%Y-%m-%d %H:%M:%S') if meeting and meeting.created_at else 'N/A'
        }

        recording_data = None
        if recording:
            recording_data = {
                'id': recording.id,
                's3_key': recording.s3_key,
                's3_url': recording.s3_url,
                'mime_type': recording.mime_type,
                'duration_sec': recording.duration_sec,
                'latitude': recording.latitude,
                'longitude': recording.longitude,
                'geo_accuracy_m': recording.geo_accuracy_m,
                'created_at': recording.created_at.strftime('%Y-%m-%d %H:%M:%S') if recording.created_at else 'N/A'
            }

        # Convert media data to dicts
        recordings_list = []
        for rec in recordings_data:
            recordings_list.append({
                'recording_id': rec.recording_id,
                'file_name': rec.file_name,
                'recording_url': rec.recording_url,
                'duration': rec.duration,
                'file_size': rec.file_size,
                'status': rec.status,
                'started_at': rec.started_at.strftime('%Y-%m-%d %H:%M:%S') if rec.started_at else 'N/A',
                'ended_at': rec.ended_at.strftime('%Y-%m-%d %H:%M:%S') if rec.ended_at else 'N/A'
            })

        signatures_list = []
        for sig in signatures_data:
            signatures_list.append({
                'signature_id': sig.signature_id,
                'signature_url': sig.signature_url,
                'purpose': sig.purpose,
                'signer_type': sig.signer_type,
                'first_name': sig.first_name,
                'last_name': sig.last_name,
                'email': sig.email,
                'signed_at': sig.signed_at.strftime('%Y-%m-%d %H:%M:%S') if sig.signed_at else 'N/A'
            })

        images_list = []
        for img in images_data:
            images_list.append({
                'image_id': img.image_id,
                'image_url': img.image_url,
                'file_name': img.file_name,
                'description': img.description,
                'capturer_type': img.capturer_type,
                'first_name': img.first_name,
                'last_name': img.last_name,
                'email': img.email,
                'captured_at': img.captured_at.strftime('%Y-%m-%d %H:%M:%S') if img.captured_at else 'N/A'
            })

        location_dict = None
        if location_data:
            # Handle both database objects and API response dictionaries
            if not isinstance(location_data, dict):
                # Database object
                location_dict = {
                    'patient_latitude': location_data.patient_latitude,
                    'patient_longitude': location_data.patient_longitude,
                    'patient_address': location_data.patient_address,
                    'patient_timestamp': location_data.patient_timestamp.strftime('%Y-%m-%d %H:%M:%S') if location_data.patient_timestamp else 'N/A',
                    'patient_accuracy': location_data.patient_accuracy,
                    'doctor_latitude': location_data.doctor_latitude,
                    'doctor_longitude': location_data.doctor_longitude,
                    'doctor_address': location_data.doctor_address,
                    'doctor_timestamp': location_data.doctor_timestamp.strftime('%Y-%m-%d %H:%M:%S') if location_data.doctor_timestamp else 'N/A',
                    'doctor_accuracy': location_data.doctor_accuracy,
                    'distance_kilometers': location_data.distance_kilometers,
                    'distance_miles': location_data.distance_miles,
                    'status': location_data.status,
                    'captured_at': location_data.captured_at.strftime('%Y-%m-%d %H:%M:%S') if location_data.captured_at else 'N/A',
                    'last_updated': location_data.last_updated.strftime('%Y-%m-%d %H:%M:%S') if location_data.last_updated else 'N/A'
                }
            else:
                # API response dictionary
                location_dict = {
                    'patient_latitude': location_data.get('patient_latitude'),
                    'patient_longitude': location_data.get('patient_longitude'),
                    'patient_address': location_data.get('patient_address'),
                    'patient_timestamp': location_data.get('patient_timestamp', 'N/A'),
                    'patient_accuracy': location_data.get('patient_accuracy'),
                    'doctor_latitude': location_data.get('doctor_latitude'),
                    'doctor_longitude': location_data.get('doctor_longitude'),
                    'doctor_address': location_data.get('doctor_address'),
                    'doctor_timestamp': location_data.get('doctor_timestamp', 'N/A'),
                    'doctor_accuracy': location_data.get('doctor_accuracy'),
                    'distance_kilometers': location_data.get('distance_kilometers'),
                    'distance_miles': location_data.get('distance_miles'),
                    'status': location_data.get('status'),
                    'captured_at': location_data.get('captured_at', 'N/A'),
                    'last_updated': location_data.get('last_updated', 'N/A')
                }

        # Generate PDF
        try:
            pdf_buffer = generate_claim_verification_report_from_db(
                claim_detail_data=claim_detail_data,
                claim_data=claim_data,
                meeting_data=meeting_data,
                recording_data=recording_data,
                recordings_data=recordings_list if recordings_list else None,
                signatures_data=signatures_list if signatures_list else None,
                images_data=images_list if images_list else None,
                location_data=location_dict
            )
        except Exception as pdf_error:
            print(f"PDF Generation Error: {str(pdf_error)}")
            print(f"Claim data: {claim_data}")
            print(f"Claim detail data: {claim_detail_data}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"PDF generation failed: {str(pdf_error)}"
            )

        # Upload PDF to S3
        try:
            # Reset buffer position to beginning for reading
            pdf_buffer.seek(0)

            # Create a copy of the PDF buffer for S3 upload
            pdf_bytes = pdf_buffer.read()
            pdf_upload_buffer = io.BytesIO(pdf_bytes)

            # Upload to S3
            s3_key = f"{claim_number}/claim_verification_report.pdf"
            s3_url = upload_fileobj_to_s3(pdf_upload_buffer, s3_key, content_type='application/pdf')

            print(f"DEBUG: PDF report uploaded to S3: {s3_url}")

        except Exception as s3_error:
            print(f"WARNING: Failed to upload PDF to S3: {str(s3_error)}")
            # Don't fail the PDF generation if S3 upload fails

        # Reset buffer position for response
        pdf_buffer.seek(0)

        return StreamingResponse(pdf_buffer, media_type="application/pdf",
                                 headers={"Content-Disposition": f"inline; filename=claim_{claim.claim_number}_preview.pdf"})

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

@router.post("/generate-report")
async def generate_claim_report(
    request: ReportGenerationRequest,
    session: AsyncSession = Depends(get_session)
):
    """Generate and send claim verification report"""

    try:
        # For now, just return success since report.py is removed
        # In future, implement email sending with backend_pdf.py
        return {
            'success': True,
            'message': 'Report generation endpoint - to be implemented'
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

@router.get("/claim-summary/{claim_number")
async def get_claim_summary(
    claim_number:int,
    session: AsyncSession = Depends(get_session)
):
    """Get comprehensive summary of claim verification status"""
    
    try:
        report_service = await create_report_service(session)
        result = await report_service.get_claim_summary(claim_number)
        
        if result['success']:
            return result
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=result.get('error', 'Claim not found')
            )
            
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )
