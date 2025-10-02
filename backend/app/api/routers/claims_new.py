import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert, update, delete
from typing import List, Union
import io

from app.db.session import get_session
from app.db.models import Claim, User, ClaimDetails
from app.db.schemas import ClaimCreate, ClaimResponse, ClaimDetailsCreate
from app.services.s3 import upload_fileobj_to_s3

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
    if isinstance(claim_id_or_number, int) or (isinstance(claim_id_or_number, str) and claim_id_or_number.isdigit() and len(claim_id_or_number) <= 5):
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
