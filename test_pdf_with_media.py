#!/usr/bin/env python3
"""
Test script for PDF generation with media data and location maps
"""

import requests
import json
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:5000"
API_BASE = f"{BASE_URL}/api"

def test_pdf_generation(claim_number: str):
    """
    Test PDF generation for a claim with media and location data
    """
    
    print(f"\n{'='*60}")
    print(f"Testing PDF Generation for Claim: {claim_number}")
    print(f"{'='*60}\n")
    
    # 1. Preview claim data (optional - to see what will be in the PDF)
    print("1. Previewing claim data...")
    preview_url = f"{API_BASE}/pdf/claim/{claim_number}/preview"
    
    try:
        response = requests.get(preview_url)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Claim found!")
            print(f"  - Patient: {data.get('claim_details', {}).get('patient_name', 'N/A')}")
            print(f"  - Images: {data.get('media_summary', {}).get('images_count', 0)}")
            print(f"  - Recordings: {data.get('media_summary', {}).get('recordings_count', 0)}")
            print(f"  - Location: {'Yes' if data.get('location') else 'No'}")
        else:
            print(f"✗ Error previewing claim: {response.status_code}")
            print(f"  Response: {response.text}")
            return
    except Exception as e:
        print(f"✗ Exception during preview: {e}")
        return
    
    # 2. Generate full PDF report with maps
    print("\n2. Generating full PDF report with maps...")
    pdf_url = f"{API_BASE}/pdf/claim/{claim_number}/report"
    
    try:
        response = requests.get(pdf_url, params={
            "include_images": True,
            "include_maps": True
        })
        
        if response.status_code == 200:
            # Save PDF to file
            filename = f"claim_report_{claim_number}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            with open(filename, 'wb') as f:
                f.write(response.content)
            print(f"✓ PDF generated successfully!")
            print(f"  - Saved to: {filename}")
            print(f"  - Size: {len(response.content) / 1024:.1f} KB")
        else:
            print(f"✗ Error generating PDF: {response.status_code}")
            print(f"  Response: {response.text}")
    except Exception as e:
        print(f"✗ Exception during PDF generation: {e}")
    
    # 3. Generate simple PDF (without full details)
    print("\n3. Generating simple PDF report...")
    simple_pdf_url = f"{API_BASE}/pdf/claim/{claim_number}/simple"
    
    try:
        response = requests.get(simple_pdf_url)
        
        if response.status_code == 200:
            # Save PDF to file
            filename = f"claim_simple_{claim_number}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            with open(filename, 'wb') as f:
                f.write(response.content)
            print(f"✓ Simple PDF generated successfully!")
            print(f"  - Saved to: {filename}")
            print(f"  - Size: {len(response.content) / 1024:.1f} KB")
        else:
            print(f"✗ Error generating simple PDF: {response.status_code}")
            print(f"  Response: {response.text}")
    except Exception as e:
        print(f"✗ Exception during simple PDF generation: {e}")


def test_webrtc_media_data(claim_id: int):
    """
    Test fetching media data from WebRTC endpoints
    """
    
    print(f"\n{'='*60}")
    print(f"Testing WebRTC Media Data for Claim ID: {claim_id}")
    print(f"{'='*60}\n")
    
    # 1. Get all media (images + recordings + location)
    print("1. Fetching all media data...")
    media_url = f"{API_BASE}/webrtc/claims/{claim_id}/media"
    
    try:
        response = requests.get(media_url)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Media data retrieved!")
            print(f"  - Total Images: {data.get('total_images', 0)}")
            print(f"  - Total Recordings: {data.get('total_recordings', 0)}")
            print(f"  - Has Location: {data.get('has_location', False)}")
            
            # Display images
            if data.get('images'):
                print(f"\n  Images:")
                for idx, img in enumerate(data['images'], 1):
                    print(f"    {idx}. Type: {img.get('image_type')}, Format: {img.get('image_format')}")
                    print(f"       View URL: {img.get('view_url')}")
                    print(f"       Download URL: {img.get('download_url')}")
            
            # Display recordings
            if data.get('recordings'):
                print(f"\n  Recordings:")
                for idx, rec in enumerate(data['recordings'], 1):
                    print(f"    {idx}. Type: {rec.get('recording_type')}, Format: {rec.get('video_format', rec.get('mime_type'))}")
                    print(f"       View URL: {rec.get('view_url')}")
                    print(f"       Download URL: {rec.get('download_url')}")
            
            # Display location
            if data.get('location'):
                loc = data['location']
                print(f"\n  Location:")
                if loc.get('doctor_latitude'):
                    print(f"    Doctor: ({loc['doctor_latitude']}, {loc['doctor_longitude']})")
                    print(f"    Address: {loc.get('doctor_address', 'N/A')}")
                if loc.get('patient_latitude'):
                    print(f"    Patient: ({loc['patient_latitude']}, {loc['patient_longitude']})")
                    print(f"    Address: {loc.get('patient_address', 'N/A')}")
                if loc.get('distance_km'):
                    print(f"    Distance: {loc['distance_km']} km")
        else:
            print(f"✗ Error fetching media: {response.status_code}")
            print(f"  Response: {response.text}")
    except Exception as e:
        print(f"✗ Exception fetching media: {e}")
    
    # 2. Get only images
    print("\n2. Fetching images only...")
    images_url = f"{API_BASE}/webrtc/claims/{claim_id}/images"
    
    try:
        response = requests.get(images_url)
        if response.status_code == 200:
            images = response.json()
            print(f"✓ Found {len(images)} images")
            for img in images:
                print(f"  - {img.get('image_type')}: {img.get('view_url')}")
        else:
            print(f"✗ Error fetching images: {response.status_code}")
    except Exception as e:
        print(f"✗ Exception fetching images: {e}")
    
    # 3. Get only recordings
    print("\n3. Fetching recordings only...")
    recordings_url = f"{API_BASE}/webrtc/claims/{claim_id}/recordings"
    
    try:
        response = requests.get(recordings_url)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Found {data.get('total_recordings', 0)} recordings")
            for rec in data.get('recordings', []):
                print(f"  - {rec.get('type')}: {rec.get('view_url')}")
        else:
            print(f"✗ Error fetching recordings: {response.status_code}")
    except Exception as e:
        print(f"✗ Exception fetching recordings: {e}")
    
    # 4. Get location data
    print("\n4. Fetching location data...")
    location_url = f"{API_BASE}/webrtc/claims/{claim_id}/locations"
    
    try:
        response = requests.get(location_url)
        if response.status_code == 200:
            locations = response.json()
            print(f"✓ Found {len(locations)} location records")
            for loc in locations:
                print(f"  - Doctor: ({loc.get('doctor_latitude')}, {loc.get('doctor_longitude')})")
                print(f"  - Patient: ({loc.get('patient_latitude')}, {loc.get('patient_longitude')})")
        else:
            print(f"✗ Error fetching locations: {response.status_code}")
    except Exception as e:
        print(f"✗ Exception fetching locations: {e}")


def main():
    """Main test function"""
    
    print("\n" + "="*60)
    print("PDF GENERATION WITH MEDIA & LOCATION TEST")
    print("="*60)
    
    # Check if backend is running
    try:
        response = requests.get(f"{API_BASE}/pdf/health")
        if response.status_code == 200:
            health = response.json()
            print(f"\n✓ Backend is running")
            print(f"  - Service: {health.get('service')}")
            print(f"  - Google Maps API: {'Configured' if health.get('google_maps_api_configured') else 'Not Configured'}")
        else:
            print(f"\n✗ Backend health check failed: {response.status_code}")
            return
    except Exception as e:
        print(f"\n✗ Cannot connect to backend: {e}")
        print(f"  Make sure the backend is running at {BASE_URL}")
        return
    
    # Test with claim number
    claim_number = input("\nEnter claim number to test (or press Enter for default 'CLAIM001'): ").strip()
    if not claim_number:
        claim_number = "CLAIM001"
    
    # Get claim ID
    try:
        claims_response = requests.get(f"{API_BASE}/claims/by-number/{claim_number}")
        if claims_response.status_code == 200:
            claim_data = claims_response.json()
            claim_id = claim_data.get('id')
            
            # Test WebRTC media data
            test_webrtc_media_data(claim_id)
            
            # Test PDF generation
            test_pdf_generation(claim_number)
        else:
            print(f"\n✗ Claim not found: {claim_number}")
            print(f"  Please make sure the claim exists in the database")
    except Exception as e:
        print(f"\n✗ Error fetching claim: {e}")
    
    print(f"\n{'='*60}")
    print("Test completed!")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
