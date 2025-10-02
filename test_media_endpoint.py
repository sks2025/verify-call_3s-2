#!/usr/bin/env python3
"""
Test script for media data integration
Tests the /fetch-media endpoint functionality
"""

import asyncio
import json
from unittest.mock import AsyncMock, MagicMock, patch
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app.api.routers.claims import fetch_media_data
from app.db.models import MediaRecordings, MediaSignatures, MediaImages, MediaLocationData

# Mock sample data that would come from external API
SAMPLE_MEDIA_DATA = {
    "recordings": [
        {
            "recording_id": "rec_001",
            "file_name": "consultation_001.mp4",
            "recording_url": "https://example.com/recording_001.mp4",
            "duration": 1800,
            "file_size": 52428800,
            "status": "completed",
            "started_at": "2024-01-15T10:00:00Z",
            "ended_at": "2024-01-15T10:30:00Z"
        },
        {
            "recording_id": "rec_002",
            "file_name": "followup_001.mp4",
            "recording_url": "https://example.com/recording_002.mp4",
            "duration": 900,
            "file_size": 26214400,
            "status": "completed",
            "started_at": "2024-01-16T14:00:00Z",
            "ended_at": "2024-01-16T14:15:00Z"
        }
    ],
    "signatures": [
        {
            "signature_id": "sig_001",
            "signature_url": "https://example.com/signature_001.png",
            "purpose": "patient_consent",
            "signer_type": "patient",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@example.com",
            "signed_at": "2024-01-15T10:45:00Z"
        },
        {
            "signature_id": "sig_002",
            "signature_url": "https://example.com/signature_002.png",
            "purpose": "doctor_certification",
            "signer_type": "doctor",
            "first_name": "Dr. Jane",
            "last_name": "Smith",
            "email": "jane.smith@hospital.com",
            "signed_at": "2024-01-15T11:00:00Z"
        }
    ],
    "images": [
        {
            "image_id": "img_001",
            "image_url": "https://example.com/image_001.jpg",
            "file_name": "wound_photo_001.jpg",
            "description": "Initial wound assessment",
            "capturer_type": "doctor",
            "first_name": "Dr. Jane",
            "last_name": "Smith",
            "email": "jane.smith@hospital.com",
            "captured_at": "2024-01-15T10:15:00Z"
        }
    ],
    "location": {
        "patient_latitude": 40.7128,
        "patient_longitude": -74.0060,
        "patient_address": "123 Main St, New York, NY",
        "patient_timestamp": "2024-01-15T10:00:00Z",
        "patient_accuracy": 10.5,
        "doctor_latitude": 40.7589,
        "doctor_longitude": -73.9851,
        "doctor_address": "456 Hospital Ave, New York, NY",
        "doctor_timestamp": "2024-01-15T10:05:00Z",
        "doctor_accuracy": 5.2,
        "distance_kilometers": 5.8,
        "distance_miles": 3.6,
        "status": "verified",
        "captured_at": "2024-01-15T10:05:00Z",
        "last_updated": "2024-01-15T10:05:00Z"
    }
}

async def test_fetch_media_endpoint():
    """Test the fetch_media_data function"""
    print("🧪 Testing /fetch-media endpoint functionality...")

    # Mock session
    mock_session = AsyncMock()

    # Mock the httpx.get call
    with patch('httpx.AsyncClient.get') as mock_get:
        # Setup mock response
        mock_response = AsyncMock()
        mock_response.status_code = 200
        mock_response.json = AsyncMock(return_value=SAMPLE_MEDIA_DATA)
        mock_get.return_value = mock_response

        # Mock database operations
        mock_session.execute = AsyncMock()
        mock_session.commit = AsyncMock()

        # Test the function
        try:
            result = await fetch_media_data("CLAIM001", mock_session)
            print("✅ fetch_media_data function executed successfully")
            print(f"📊 Result: {result}")

            # Verify the function made the expected calls
            assert mock_get.called, "httpx.get should have been called"
            print("✅ HTTP request was made to external API")

            # Check if database operations were attempted
            assert mock_session.execute.called, "Database operations should have been executed"
            print("✅ Database operations were attempted")

            # Check if commit was called
            assert mock_session.commit.called, "Database commit should have been called"
            print("✅ Database transaction was committed")

            return True

        except Exception as e:
            print(f"❌ Test failed: {str(e)}")
            return False

async def test_pdf_generation():
    """Test PDF generation with media data"""
    print("\n🧪 Testing PDF generation with media data...")

    try:
        from app.services.backend_pdf import generate_claim_verification_report_from_db

        # Sample data for PDF generation
        claim_detail_data = {
            'claim_number': 'CLAIM001',
            'patient_name': 'John Doe',
            'diagnosis': 'Sample diagnosis'
        }

        claim_data = {
            'claim_number': 'CLAIM001',
            'patient_mobile': '1234567890',
            'hospital_city': 'New York',
            'hospital_state': 'NY',
            'language': 'English',
            'status': 'Active',
            'created_at': '2024-01-15'
        }

        # Test PDF generation without media data first
        pdf_buffer = generate_claim_verification_report_from_db(
            claim_detail_data=claim_detail_data,
            claim_data=claim_data
        )

        print("✅ PDF generation without media data successful")

        # Test PDF generation with media data
        recordings_data = SAMPLE_MEDIA_DATA["recordings"]
        signatures_data = SAMPLE_MEDIA_DATA["signatures"]
        images_data = SAMPLE_MEDIA_DATA["images"]
        location_data = SAMPLE_MEDIA_DATA["location"]

        pdf_buffer_with_media = generate_claim_verification_report_from_db(
            claim_detail_data=claim_detail_data,
            claim_data=claim_data,
            recordings_data=recordings_data,
            signatures_data=signatures_data,
            images_data=images_data,
            location_data=location_data
        )

        print("✅ PDF generation with media data successful")

        # Check if PDF buffer has content
        pdf_buffer_with_media.seek(0, 2)  # Seek to end
        pdf_size = pdf_buffer_with_media.tell()
        pdf_buffer_with_media.seek(0)  # Reset to beginning

        if pdf_size > 1000:  # Reasonable minimum size for a PDF with content
            print(f"✅ PDF generated successfully with size: {pdf_size} bytes")
            return True
        else:
            print(f"❌ PDF too small: {pdf_size} bytes")
            return False

    except Exception as e:
        print(f"❌ PDF generation test failed: {str(e)}")
        return False

async def main():
    """Run all tests"""
    print("🚀 Starting Media Data Integration Tests\n")

    # Test 1: Endpoint functionality
    endpoint_test = await test_fetch_media_endpoint()

    # Test 2: PDF generation
    pdf_test = await test_pdf_generation()

    # Summary
    print("\n📋 Test Results Summary:")
    print(f"Endpoint Test: {'✅ PASSED' if endpoint_test else '❌ FAILED'}")
    print(f"PDF Test: {'✅ PASSED' if pdf_test else '❌ FAILED'}")

    if endpoint_test and pdf_test:
        print("\n🎉 All tests passed! Media data integration is working correctly.")
        return True
    else:
        print("\n⚠️  Some tests failed. Please review the implementation.")
        return False

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
