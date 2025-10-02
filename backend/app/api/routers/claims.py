import json
import httpx
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert, update, delete
from typing import List, Union
import io
import os

from app.db.session import get_session
from app.db.models import Claim, User, ClaimDetails, ClaimProgress, MediaRecordings, MediaSignatures, MediaImages, MediaLocationData
from app.db.schemas import ClaimCreate, ClaimResponse, ClaimDetailsCreate, ClaimProgressCreate, ClaimProgressResponse
from app.services.s3 import upload_fileobj_to_s3
import json

router = APIRouter(prefix="/claims", tags=["claims"])

@router.post("/", response_model=ClaimResponse, status_code=201)
async def create_claim(
    claim: ClaimCreate,
    session: AsyncSession = Depends(get_session)
    # current_user: User = Depends(get_current_user)  # TODO: Add authentication
):
    # For now, we'll use a dummy user_id = 1
    # In production, this should come from the authenticated user
    user_id = 1

    # Check if claim number already exists (case insensitive)
    result = await session.execute(select(Claim).where(Claim.claim_number.ilike(claim.claim_number)))
    existing_claim = result.scalar_one_or_none()

    if existing_claim:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Claim with this number already exists"
        )

    # Create new claim
    stmt = insert(Claim).values(
        claim_number=claim.claim_number,
        patient_mobile=claim.patient_mobile,
        hospital_city=claim.hospital_city,
        hospital_state=claim.hospital_state,
        language=claim.language,
        user_id=user_id
    ).returning(Claim)

    result = await session.execute(stmt)
    new_claim = result.scalar_one()
    await session.commit()

    # Upload claim data to S3 as JSON
    try:
        claim_data = {
            'id': new_claim.id,
            'claim_number': new_claim.claim_number,
            'patient_mobile': new_claim.patient_mobile,
            'hospital_city': new_claim.hospital_city,
            'hospital_state': new_claim.hospital_state,
            'language': new_claim.language,
            'status': new_claim.status,
            'created_at': new_claim.created_at.isoformat() if new_claim.created_at else None
        }

        # Convert to JSON string and then to bytes
        claim_json = json.dumps(claim_data, indent=2)
        claim_bytes = claim_json.encode('utf-8')

        # Create a file-like object from bytes
        claim_file_obj = io.BytesIO(claim_bytes)

        # Upload to S3 with claim number as filename
        s3_key = f"{claim.claim_number}/claim_data.json"
        s3_url = upload_fileobj_to_s3(claim_file_obj, s3_key, content_type='application/json')

        print(f"DEBUG: Claim data uploaded to S3: {s3_url}")

    except Exception as e:
        print(f"WARNING: Failed to upload claim data to S3: {str(e)}")
        # Don't fail the claim creation if S3 upload fails

    return new_claim

@router.get("/", response_model=List[ClaimResponse])
async def get_claims(
    session: AsyncSession = Depends(get_session)
    # current_user: User = Depends(get_current_user)  # TODO: Add authentication
):
    # For now, get all claims
    # In production, filter by current_user.id
    result = await session.execute(select(Claim).order_by(Claim.created_at.desc()))
    claims = result.scalars().all()
    print(f"DEBUG: Retrieved {len(claims)} claims from database")
    for claim in claims:
        print(f"DEBUG: Claim {claim.id}: {claim.claim_number}, status: {claim.status}, created_at: {claim.created_at}")
    return claims

@router.get("/{claim_id_or_number}", response_model=ClaimResponse)
async def get_claim(
    claim_id_or_number: Union[int, str],
    session: AsyncSession = Depends(get_session)
    # current_user: User = Depends(get_current_user)  # TODO: Add authentication
):
    # Treat as ID only if it's a short digit string (<=5 chars), otherwise treat as claim_number
    if isinstance(claim_id_or_number, int) or (isinstance(claim_id_or_number, str) and claim_id_or_number.isdigit() and len(claim_id_or_number) <= 2):
        claim_id = int(claim_id_or_number)
        result = await session.execute(select(Claim).where(Claim.id == claim_id))
    else:
        result = await session.execute(select(Claim).where(Claim.claim_number == claim_id_or_number))

    claim = result.scalar_one_or_none()

    if not claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Claim not found"
        )

    return claim

@router.get("/by-number/{claim_number}", response_model=ClaimResponse)
async def get_claim_by_number(
    claim_number: str,
    session: AsyncSession = Depends(get_session)
    # current_user: User = Depends(get_current_user)  # TODO: Add authentication
):
    result = await session.execute(select(Claim).where(Claim.claim_number == claim_number))
    claim = result.scalar_one_or_none()

    if not claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Claim not found"
        )

    return claim

@router.get("/claim-number/{claim_id}")
async def get_claim_number(
    claim_id: int,
    session: AsyncSession = Depends(get_session)
    # current_user: User = Depends(get_current_user)  # TODO: Add authentication
):
    result = await session.execute(select(Claim).where(Claim.id == claim_id))
    claim = result.scalar_one_or_none()

    if not claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Claim not found"
        )

    return {"claim_number": claim.claim_number}

@router.put("/{claim_number}", response_model=ClaimResponse)
async def update_claim(
    claim_number: str,
    claim_update: ClaimCreate,
    session: AsyncSession = Depends(get_session)
    # current_user: User = Depends(get_current_user)  # TODO: Add authentication
):
    # Check if claim exists
    result = await session.execute(select(Claim).where(Claim.id == claim_number))
    existing_claim = result.scalar_one_or_none()

    if not existing_claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Claim not found"
        )

    # Update claim
    stmt = update(Claim).where(Claim.claim_number == claim_number).values(
        claim_number=claim_update.claim_number,
        patient_mobile=claim_update.patient_mobile,
        hospital_city=claim_update.hospital_city,
        hospital_state=claim_update.hospital_state,
        language=claim_update.language
    ).returning(Claim)

    result = await session.execute(stmt)
    updated_claim = result.scalar_one()
    await session.commit()

    return updated_claim

@router.delete("/{claim_number}")
async def delete_claim(
    claim_number: str,
    session: AsyncSession = Depends(get_session)
    # current_user: User = Depends(get_current_user)  # TODO: Add authentication
):
    # Check if claim exists
    result = await session.execute(select(Claim).where(Claim.claim_number == claim_number))
    existing_claim = result.scalar_one_or_none()

    if not existing_claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Claim not found"
        )

    # Delete claim
    await session.execute(delete(Claim).where(Claim.claim_number == claim_number))
    await session.commit()

    return {"message": "Claim deleted successfully"}

@router.put("/{claim_number}/details", status_code=200)
async def update_claim_details(
    claim_number: str,
    claim_details: ClaimDetailsCreate,
    session: AsyncSession = Depends(get_session)
    # current_user: User = Depends(get_current_user)  # TODO: Add authentication
):
    # Check if claim exists
    result = await session.execute(select(Claim).where(Claim.claim_number == claim_number))
    existing_claim = result.scalar_one_or_none()

    if not existing_claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Claim not found"
        )

    # Check if claim details already exist
    result = await session.execute(select(ClaimDetails).where(ClaimDetails.claim_number == claim_number))
    existing_details = result.scalar_one_or_none()

    # Prepare data for insert/update
    details_data = claim_details.model_dump(exclude_unset=True)

    # Convert date strings to datetime objects if present
    from datetime import datetime
    date_fields = ['doj', 'date_of_admission', 'date_of_discharge', 'case_received_date', 'vi_completed_date']
    for field in date_fields:
        if field in details_data:
            if details_data[field] and details_data[field] != '':
                try:
                    # Handle both ISO format and date-only format (YYYY-MM-DD)
                    date_str = details_data[field]
                    if 'T' in date_str:
                        details_data[field] = datetime.fromisoformat(date_str)
                    else:
                        # Parse date-only format and set time to 00:00:00
                        details_data[field] = datetime.strptime(date_str, '%Y-%m-%d')
                except ValueError:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Invalid date format for {field}: {details_data[field]}"
                    )
            else:
                # Set empty strings to None for date fields
                details_data[field] = None

    if existing_details:
        # Update existing details
        stmt = update(ClaimDetails).where(ClaimDetails.claim_number == claim_number).values(**details_data)
        await session.execute(stmt)
        message = "Claim details updated successfully"
    else:
        # Create new details
        details_data['claim_number'] = claim_number
        stmt = insert(ClaimDetails).values(**details_data)
        await session.execute(stmt)
        message = "Claim details created successfully"

    await session.commit()

    # Upload updated claim details to S3 as JSON
    try:
        # Get the updated claim details from database
        result = await session.execute(select(ClaimDetails).where(ClaimDetails.claim_number == claim_number))
        updated_details = result.scalar_one_or_none()

        if updated_details:
            details_data_for_s3 = {
                'id': updated_details.id,
                'claim_number': updated_details.claim_number,
                'patient_name': updated_details.patient_name,
                'doj': updated_details.doj.isoformat() if updated_details.doj else None,
                'patient_relationship': updated_details.patient_relationship,
                'mobile_number': updated_details.mobile_number,
                'insured_name': updated_details.insured_name,
                'product': updated_details.product,
                'hospital_name': updated_details.hospital_name,
                'hospital_location': updated_details.hospital_location,
                'age': updated_details.age,
                'diagnosis': updated_details.diagnosis,
                'date_of_admission': updated_details.date_of_admission.isoformat() if updated_details.date_of_admission else None,
                'date_of_discharge': updated_details.date_of_discharge.isoformat() if updated_details.date_of_discharge else None,
                'policy_type': updated_details.policy_type,
                'employment_details': updated_details.employment_details,
                'informer_name': updated_details.informer_name,
                'informer_relation': updated_details.informer_relation,
                'patient_statement': updated_details.patient_statement,
                'current_status': updated_details.current_status,
                'claim_history': updated_details.claim_history,
                'other_health_insurance': updated_details.other_health_insurance,
                'treating_doctor': updated_details.treating_doctor,
                'advance_paid': updated_details.advance_paid,
                'room_type': updated_details.room_type,
                'icu_stay': updated_details.icu_stay,
                'tests_done': updated_details.tests_done,
                'treatments_given': updated_details.treatments_given,
                'previous_treatment': updated_details.previous_treatment,
                'past_hospitalizations': updated_details.past_hospitalizations,
                'past_surgery': updated_details.past_surgery,
                'covid_vaccination': updated_details.covid_vaccination,
                'social_habits': updated_details.social_habits,
                'patient_seen_on_call': updated_details.patient_seen_on_call,
                'iv_line_active': updated_details.iv_line_active,
                'patient_joined_on_time': updated_details.patient_joined_on_time,
                'final_assessment': updated_details.final_assessment,
                'conclusion_type': updated_details.conclusion_type,
                'case_received_date': updated_details.case_received_date.isoformat() if updated_details.case_received_date else None,
                'vi_completed_date': updated_details.vi_completed_date.isoformat() if updated_details.vi_completed_date else None,
                'investigating_doctor': updated_details.investigating_doctor,
                'match_score': updated_details.match_score,
                'geo_location': updated_details.geo_location,
                'aadhar_url': updated_details.aadhar_url,
                'created_at': updated_details.created_at.isoformat() if updated_details.created_at else None
            }

            # claim_number is already available

            # Convert to JSON and upload to S3
            details_json = json.dumps(details_data_for_s3, indent=2)
            details_bytes = details_json.encode('utf-8')
            details_file_obj = io.BytesIO(details_bytes)

            s3_key = f"{claim_number}/claim_details.json"
            s3_url = upload_fileobj_to_s3(details_file_obj, s3_key, content_type='application/json')

            print(f"DEBUG: Claim details uploaded to S3: {s3_url}")

    except Exception as e:
        print(f"WARNING: Failed to upload claim details to S3: {str(e)}")
        # Don't fail the details update if S3 upload fails

    print(f"DEBUG: Saved claim details for claim_number {claim_number}: {details_data}")

    return {"message": message}

@router.put("/{claim_number}/status")
async def update_claim_status(
    claim_number: str,
    status_update: dict,
    session: AsyncSession = Depends(get_session)
    # current_user: User = Depends(get_current_user)  # TODO: Add authentication
):
    """Update claim status (e.g., to 'closed' when verification is completed)"""
    # Check if claim exists
    result = await session.execute(select(Claim).where(Claim.claim_number == claim_number))
    existing_claim = result.scalar_one_or_none()

    if not existing_claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Claim not found"
        )

    # Update claim status
    new_status = status_update.get("status")
    if not new_status:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Status is required"
        )

    # Validate status
    valid_statuses = ["open", "closed", "in_progress", "pending"]
    if new_status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
        )

    stmt = update(Claim).where(Claim.claim_number == claim_number).values(
        status=new_status
    ).returning(Claim)

    result = await session.execute(stmt)
    updated_claim = result.scalar_one()
    await session.commit()

    return updated_claim

@router.get("/{claim_number}/progress", response_model=ClaimProgressResponse)
async def get_claim_progress(
    claim_number: str,
    session: AsyncSession = Depends(get_session)
    # current_user: User = Depends(get_current_user)  # TODO: Add authentication
):
    """Get progress for a specific claim"""
    # Check if claim exists
    result = await session.execute(select(Claim).where(Claim.claim_number == claim_number))
    existing_claim = result.scalar_one_or_none()

    if not existing_claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Claim not found"
        )

    # Get or create progress record
    result = await session.execute(select(ClaimProgress).where(ClaimProgress.claim_number == claim_number))
    progress = result.scalar_one_or_none()

    if not progress:
        # Create initial progress record
        progress_data = {
            "claim_number": claim_number,
            "current_step": 1,
            "completed_steps": "[]",
            "session_id": None
        }
        stmt = insert(ClaimProgress).values(**progress_data).returning(ClaimProgress)
        result = await session.execute(stmt)
        progress = result.scalar_one()
        await session.commit()

    # Convert completed_steps from JSON string to list
    completed_steps_list = json.loads(progress.completed_steps) if progress.completed_steps else []

    # Parse form data from JSON strings
    step1_data = json.loads(progress.step1_data) if progress.step1_data else None
    step2_data = json.loads(progress.step2_data) if progress.step2_data else None
    step3_data = json.loads(progress.step3_data) if progress.step3_data else None

    return ClaimProgressResponse(
        id=progress.id,
        claim_number=progress.claim_number,
        current_step=progress.current_step,
        completed_steps=completed_steps_list,
        session_id=progress.session_id,
        last_updated=progress.last_updated,
        step1_data=step1_data,
        step2_data=step2_data,
        step3_data=step3_data
    )

@router.put("/{claim_number}/progress", response_model=ClaimProgressResponse)
async def update_claim_progress(
    claim_number: str,
    progress_update: ClaimProgressCreate,
    session: AsyncSession = Depends(get_session)
    # current_user: User = Depends(get_current_user)  # TODO: Add authentication
):
    """Update progress for a specific claim"""
    # Check if claim exists
    result = await session.execute(select(Claim).where(Claim.claim_number == claim_number))
    existing_claim = result.scalar_one_or_none()

    if not existing_claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Claim not found"
        )

    # Get existing progress or create new one
    result = await session.execute(select(ClaimProgress).where(ClaimProgress.claim_number == claim_number))
    existing_progress = result.scalar_one_or_none()

    progress_data = {
        "current_step": progress_update.current_step,
        "completed_steps": json.dumps(progress_update.completed_steps),
        "session_id": progress_update.session_id,
        "step1_data": json.dumps(progress_update.step1_data) if progress_update.step1_data else None,
        "step2_data": json.dumps(progress_update.step2_data) if progress_update.step2_data else None,
        "step3_data": json.dumps(progress_update.step3_data) if progress_update.step3_data else None
    }

    if existing_progress:
        # Update existing progress
        stmt = update(ClaimProgress).where(ClaimProgress.claim_number == claim_number).values(**progress_data)
        await session.execute(stmt)
    else:
        # Create new progress record
        progress_data["claim_number"] = claim_number
        stmt = insert(ClaimProgress).values(**progress_data)
        await session.execute(stmt)

    await session.commit()

    # Return updated progress
    result = await session.execute(select(ClaimProgress).where(ClaimProgress.claim_number == claim_number))
    progress = result.scalar_one()

    completed_steps_list = json.loads(progress.completed_steps) if progress.completed_steps else []
    step1_data = json.loads(progress.step1_data) if progress.step1_data else None
    step2_data = json.loads(progress.step2_data) if progress.step2_data else None
    step3_data = json.loads(progress.step3_data) if progress.step3_data else None

    return ClaimProgressResponse(
        id=progress.id,
        claim_number=progress.claim_number,
        current_step=progress.current_step,
        completed_steps=completed_steps_list,
        session_id=progress.session_id,
        last_updated=progress.last_updated,
        step1_data=step1_data,
        step2_data=step2_data,
        step3_data=step3_data
    )

@router.post("/{claim_number}/progress/complete-step")
async def complete_claim_step(
    claim_number: str,
    step_data: dict,
    session: AsyncSession = Depends(get_session)
    # current_user: User = Depends(get_current_user)  # TODO: Add authentication
):
    """Mark a step as completed for a specific claim"""
    step_id = step_data.get("step_id")
    session_id = step_data.get("session_id")

    if not step_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="step_id is required"
        )

    # Check if claim exists
    result = await session.execute(select(Claim).where(Claim.claim_number == claim_number))
    existing_claim = result.scalar_one_or_none()

    if not existing_claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Claim not found"
        )

    # Get existing progress or create new one
    result = await session.execute(select(ClaimProgress).where(ClaimProgress.claim_number == claim_number))
    existing_progress = result.scalar_one_or_none()

    if existing_progress:
        # Update existing progress
        completed_steps = json.loads(existing_progress.completed_steps) if existing_progress.completed_steps else []
        if step_id not in completed_steps:
            completed_steps.append(step_id)

        # Update current step if this step is higher
        new_current_step = max(existing_progress.current_step, step_id + 1)

        progress_data = {
            "current_step": new_current_step,
            "completed_steps": json.dumps(completed_steps),
            "session_id": session_id or existing_progress.session_id,
            "step1_data": existing_progress.step1_data,
            "step2_data": existing_progress.step2_data,
            "step3_data": existing_progress.step3_data
        }

        stmt = update(ClaimProgress).where(ClaimProgress.claim_number == claim_number).values(**progress_data)
        await session.execute(stmt)
    else:
        # Create new progress record
        progress_data = {
            "claim_number": claim_number,
            "current_step": step_id + 1,
            "completed_steps": json.dumps([step_id]),
            "session_id": session_id,
            "step1_data": None,
            "step2_data": None,
            "step3_data": None
        }
        stmt = insert(ClaimProgress).values(**progress_data)
        await session.execute(stmt)

    await session.commit()

    return {"message": f"Step {step_id} completed successfully"}


@router.post("/{claim_number}/fetch-media")
async def fetch_and_store_media_data(
    claim_number: str,
    session: AsyncSession = Depends(get_session)
):
    """Fetch media data from external API and store in database"""

    # Check if claim exists
    result = await session.execute(select(Claim).where(Claim.claim_number == claim_number))
    existing_claim = result.scalar_one_or_none()

    if not existing_claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Claim not found"
        )

    # External API URL
    external_api_url = f"http://localhost:5000/api/media/all-media/{claim_number}"

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                external_api_url,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            api_data = response.json()

        if not api_data.get("success"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"External API returned error: {api_data.get('message', 'Unknown error')}"
            )

        data = api_data.get("data", {})
        room_id = data.get("roomId")
        message = api_data.get("message", "")

        # Clear existing media data for this claim to avoid duplicates
        await session.execute(delete(MediaRecordings).where(MediaRecordings.claim_number == claim_number))
        await session.execute(delete(MediaSignatures).where(MediaSignatures.claim_number == claim_number))
        await session.execute(delete(MediaImages).where(MediaImages.claim_number == claim_number))
        await session.execute(delete(MediaLocationData).where(MediaLocationData.claim_number == claim_number))

        # Store recordings
        recordings = data.get("recordings", [])
        for recording in recordings:
            recording_data = {
                "claim_number": claim_number,
                "recording_id": recording["id"],
                "file_name": recording["fileName"],
                "recording_url": recording["recordingUrl"],
                "duration": recording.get("duration"),
                "file_size": recording["fileSize"],
                "started_at": datetime.fromisoformat(recording["startedAt"].replace('Z', '+00:00')).replace(tzinfo=None),
                "ended_at": datetime.fromisoformat(recording["endedAt"].replace('Z', '+00:00')).replace(tzinfo=None),
                "status": recording["status"],
                "created_at": datetime.fromisoformat(recording["createdAt"].replace('Z', '+00:00')).replace(tzinfo=None)
            }
            await session.execute(insert(MediaRecordings).values(recording_data))

        # Store doctor signatures
        doctor_signatures = data.get("doctorSignatures", [])
        for sig in doctor_signatures:
            sig_data = {
                "claim_number": claim_number,
                "signature_id": sig["id"],
                "signature_url": sig["signatureUrl"],
                "purpose": sig["purpose"],
                "signed_at": datetime.fromisoformat(sig["signedAt"].replace('Z', '+00:00')).replace(tzinfo=None),
                "signer_type": "doctor",
                "first_name": sig["doctor"]["firstName"],
                "last_name": sig["doctor"]["lastName"],
                "email": sig["doctor"]["email"]
            }
            await session.execute(insert(MediaSignatures).values(sig_data))

        # Store patient signatures
        patient_signatures = data.get("patientSignatures", [])
        for sig in patient_signatures:
            sig_data = {
                "claim_number": claim_number,
                "signature_id": sig["id"],
                "signature_url": sig["signatureUrl"],
                "purpose": sig["purpose"],
                "signed_at": datetime.fromisoformat(sig["signedAt"].replace('Z', '+00:00')).replace(tzinfo=None),
                "signer_type": "patient",
                "first_name": sig["patient"]["firstName"] if sig.get("patient") else "",
                "last_name": sig["patient"]["lastName"] if sig.get("patient") else "",
                "email": sig["patient"]["email"] if sig.get("patient") else ""
            }
            await session.execute(insert(MediaSignatures).values(sig_data))

        # Store doctor images
        doctor_images = data.get("doctorImages", [])
        for img in doctor_images:
            img_data = {
                "claim_number": claim_number,
                "image_id": img["id"],
                "image_url": img["imageUrl"],
                "file_name": img["fileName"],
                "description": img.get("description"),
                "captured_at": datetime.fromisoformat(img["capturedAt"].replace('Z', '+00:00')).replace(tzinfo=None),
                "capturer_type": "doctor",
                "first_name": img["doctor"]["firstName"],
                "last_name": img["doctor"]["lastName"],
                "email": img["doctor"]["email"]
            }
            await session.execute(insert(MediaImages).values(img_data))

        # Store patient images
        patient_images = data.get("patientImages", [])
        for img in patient_images:
            img_data = {
                "claim_number": claim_number,
                "image_id": img["id"],
                "image_url": img["imageUrl"],
                "file_name": img["fileName"],
                "description": img.get("description"),
                "captured_at": datetime.fromisoformat(img["capturedAt"].replace('Z', '+00:00')).replace(tzinfo=None),
                "capturer_type": "patient",
                "first_name": img["patient"]["firstName"] if img.get("patient") else "",
                "last_name": img["patient"]["lastName"] if img.get("patient") else "",
                "email": img["patient"]["email"] if img.get("patient") else ""
            }
            await session.execute(insert(MediaImages).values(img_data))

        # Store location data
        location_data = data.get("locationData")
        if location_data:
            loc_data = {
                "claim_number": claim_number,
                "patient_latitude": location_data["patient"]["latitude"],
                "patient_longitude": location_data["patient"]["longitude"],
                "patient_address": location_data["patient"]["address"],
                "patient_timestamp": datetime.fromisoformat(location_data["patient"]["timestamp"].replace('Z', '+00:00')).replace(tzinfo=None),
                "patient_accuracy": location_data["patient"]["accuracy"],
                "doctor_latitude": location_data["doctor"]["latitude"],
                "doctor_longitude": location_data["doctor"]["longitude"],
                "doctor_address": location_data["doctor"]["address"],
                "doctor_timestamp": datetime.fromisoformat(location_data["doctor"]["timestamp"].replace('Z', '+00:00')).replace(tzinfo=None),
                "doctor_accuracy": location_data["doctor"]["accuracy"],
                "distance_kilometers": location_data["distance"]["kilometers"],
                "distance_miles": location_data["distance"]["miles"],
                "status": location_data["status"],
                "captured_at": datetime.fromisoformat(location_data["capturedAt"].replace('Z', '+00:00')).replace(tzinfo=None),
                "last_updated": datetime.fromisoformat(location_data["lastUpdated"].replace('Z', '+00:00')).replace(tzinfo=None)
            }
            await session.execute(insert(MediaLocationData).values(loc_data))

        await session.commit()

        return {
            "success": True,
            "message": f"Media data fetched and stored for claim {claim_number}",
            "room_id": room_id,
            "summary": data.get("summary", {})
        }

    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"External API error: {e.response.status_code} - {e.response.text}"
        )
    except httpx.RequestError as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Failed to connect to external API: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

@router.get("/{claim_number}/preview")
async def preview_claim_data(
    claim_number: str,
    session: AsyncSession = Depends(get_session)
):
    """
    Preview claim data that will be included in PDF
    This endpoint provides backward compatibility for existing clients
    """
    try:
        from app.services.pdf_generator import fetch_claim_data_from_db
        
        # Fetch claim data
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
                    "patient_latitude": location.get('patient_latitude'),
                    "patient_longitude": location.get('patient_longitude'),
                    "patient_address": location.get('patient_address', 'N/A'),
                    "patient_location_accuracy": location.get('patient_location_accuracy')
                }
        elif claim_data.get("media_location"):
            media_location = claim_data["media_location"]
            result["location"] = {
                "patient_latitude": media_location.patient_latitude,
                "patient_longitude": media_location.patient_longitude,
                "patient_address": media_location.patient_address or "N/A",
                "patient_location_accuracy": media_location.patient_accuracy
            }
        
        # Media counts
        result["media_summary"] = {
            "recordings_count": len(claim_data.get("recordings", [])) + len(claim_data.get("media_recordings", [])),
            "images_count": len(claim_data.get("images", [])) + len(claim_data.get("media_images", [])),
            "signatures_count": len(claim_data.get("media_signatures", [])),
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

@router.get("/{claim_number}/pdf")
async def generate_claim_pdf(
    claim_number: str,
    session: AsyncSession = Depends(get_session),
    include_images: bool = True,
    include_maps: bool = True
):
    """
    Generate PDF report for a claim
    This endpoint provides backward compatibility for existing clients
    """
    try:
        from app.services.pdf_generator import generate_pdf_for_claim
        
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
        
        # Prepare response
        pdf_buffer.seek(0)
        
        return StreamingResponse(
            io.BytesIO(pdf_buffer.read()),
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
