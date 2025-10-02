#!/usr/bin/env python3
"""
Test script to demonstrate the new claim-based media API endpoints
"""

import requests
import json

# Base URL for the API
BASE_URL = "http://localhost:5000/api"

def test_claim_media_endpoints():
    """Test the new claim-based media endpoints"""
    
    print("🧪 Testing Claim Media API Endpoints")
    print("=" * 50)
    
    # Test data
    claim_id = 1  # Replace with actual claim ID
    meeting_id = "test_meeting_123"
    
    # 1. Test dual image capture with claim_id
    print("\n1. Testing dual image capture with claim_id...")
    
    # Sample base64 image data (1x1 pixel PNG)
    sample_image_data = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
    
    capture_data = {
        "meeting_id": meeting_id,
        "claim_id": claim_id,
        "doctor_image_data": sample_image_data,
        "patient_image_data": sample_image_data,
        "image_format": "png"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/webrtc/images/capture-dual",
            json=capture_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Dual image capture successful!")
            print(f"   Doctor image ID: {result['doctor_image']['id']}")
            print(f"   Patient image ID: {result['patient_image']['id']}")
            print(f"   Doctor view URL: {result['doctor_image']['view_url']}")
            print(f"   Patient view URL: {result['patient_image']['view_url']}")
            
            doctor_image_id = result['doctor_image']['id']
            patient_image_id = result['patient_image']['id']
        else:
            print(f"❌ Dual image capture failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return
            
    except Exception as e:
        print(f"❌ Error testing dual image capture: {e}")
        return
    
    # 2. Test viewing individual images
    print(f"\n2. Testing image viewing...")
    
    try:
        # Test doctor image view
        response = requests.get(f"{BASE_URL}/webrtc/images/{doctor_image_id}/view")
        if response.status_code == 200:
            print(f"✅ Doctor image view successful! Content-Type: {response.headers.get('content-type')}")
        else:
            print(f"❌ Doctor image view failed: {response.status_code}")
        
        # Test patient image view
        response = requests.get(f"{BASE_URL}/webrtc/images/{patient_image_id}/view")
        if response.status_code == 200:
            print(f"✅ Patient image view successful! Content-Type: {response.headers.get('content-type')}")
        else:
            print(f"❌ Patient image view failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error testing image viewing: {e}")
    
    # 3. Test getting images by claim ID
    print(f"\n3. Testing get images by claim ID...")
    
    try:
        response = requests.get(f"{BASE_URL}/webrtc/claims/{claim_id}/images")
        if response.status_code == 200:
            images = response.json()
            print(f"✅ Found {len(images)} images for claim {claim_id}")
            for img in images:
                print(f"   - Image ID: {img['id']}, Type: {img['image_type']}, View URL: {img['view_url']}")
        else:
            print(f"❌ Get images by claim failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Error testing get images by claim: {e}")
    
    # 4. Test getting recordings by claim ID
    print(f"\n4. Testing get recordings by claim ID...")
    
    try:
        response = requests.get(f"{BASE_URL}/webrtc/claims/{claim_id}/recordings")
        if response.status_code == 200:
            result = response.json()
            recordings = result['recordings']
            print(f"✅ Found {len(recordings)} recordings for claim {claim_id}")
            for rec in recordings:
                print(f"   - Recording ID: {rec['id']}, Duration: {rec['duration_sec']}s, View URL: {rec['view_url']}")
        else:
            print(f"❌ Get recordings by claim failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Error testing get recordings by claim: {e}")
    
    # 5. Test getting all media by claim ID
    print(f"\n5. Testing get all media by claim ID...")
    
    try:
        response = requests.get(f"{BASE_URL}/webrtc/claims/{claim_id}/media")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Found {result['total_images']} images and {result['total_recordings']} recordings for claim {claim_id}")
            print("   Images:")
            for img in result['images']:
                print(f"     - {img['image_type']}: {img['view_url']}")
            print("   Recordings:")
            for rec in result['recordings']:
                print(f"     - Duration {rec['duration_sec']}s: {rec['view_url']}")
        else:
            print(f"❌ Get all media by claim failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Error testing get all media by claim: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Claim Media API testing completed!")

if __name__ == "__main__":
    test_claim_media_endpoints()
