#!/usr/bin/env python3
"""
Test script to verify WebRTC API integration with PDF generation
"""

import requests
import json

# Configuration
BASE_URL = "http://localhost:5000"
API_BASE = f"{BASE_URL}/api"

def test_webrtc_media_api():
    """Test the WebRTC media API directly"""
    print("Testing WebRTC Media API")
    print("=" * 40)
    
    # Test with the claim ID that has rich data
    claim_id = 123456654321
    
    print(f"Testing claim ID: {claim_id}")
    
    try:
        response = requests.get(f"{API_BASE}/webrtc/claims/{claim_id}/media", timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ WebRTC API is working")
            print(f"   Total Images: {data.get('total_images', 0)}")
            print(f"   Total Recordings: {data.get('total_recordings', 0)}")
            print(f"   Has Location: {data.get('has_location', False)}")
            
            if data.get('location'):
                location = data['location']
                print(f"   Location: {location.get('patient_latitude')}, {location.get('patient_longitude')}")
                print(f"   Address: {location.get('patient_address')}")
            
            return data
        else:
            print(f"❌ WebRTC API failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
        return None

def test_claim_preview_with_webrtc():
    """Test claim preview with WebRTC integration"""
    print("\nTesting Claim Preview with WebRTC Integration")
    print("=" * 50)
    
    # Test with claim number that maps to the claim ID with rich data
    claim_number = "123456789"  # This should map to claim ID 123456654321
    
    print(f"Testing claim number: {claim_number}")
    
    try:
        response = requests.get(f"{API_BASE}/claims/{claim_number}/preview", timeout=15)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Claim preview is working")
            
            # Check if we have rich data now
            media_summary = data.get('media_summary', {})
            print(f"   Media Summary:")
            print(f"     - Recordings: {media_summary.get('recordings_count', 0)}")
            print(f"     - Images: {media_summary.get('images_count', 0)}")
            print(f"     - Signatures: {media_summary.get('signatures_count', 0)}")
            print(f"     - Meetings: {media_summary.get('meetings_count', 0)}")
            
            if data.get('location'):
                location = data['location']
                print(f"   Location Data:")
                print(f"     - Latitude: {location.get('patient_latitude')}")
                print(f"     - Longitude: {location.get('patient_longitude')}")
                print(f"     - Address: {location.get('patient_address')}")
                print(f"     - Accuracy: {location.get('patient_location_accuracy')}")
            
            # Check if we have rich data (not just empty counts)
            if (media_summary.get('recordings_count', 0) > 0 or 
                media_summary.get('images_count', 0) > 0 or 
                data.get('location')):
                print("✅ Rich data is now available!")
                return True
            else:
                print("ℹ️  Still getting empty data - may need to check claim ID mapping")
                return False
                
        elif response.status_code == 404:
            print("ℹ️  Claim not found")
            return False
        else:
            print(f"❌ Unexpected status code: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
        return False

def test_pdf_generation_with_webrtc():
    """Test PDF generation with WebRTC integration"""
    print("\nTesting PDF Generation with WebRTC Integration")
    print("=" * 50)
    
    claim_number = "123456789"
    
    print(f"Testing PDF generation for claim: {claim_number}")
    
    try:
        response = requests.get(f"{API_BASE}/claims/{claim_number}/pdf", timeout=60)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            content_type = response.headers.get('content-type', '')
            if 'application/pdf' in content_type:
                pdf_size = len(response.content)
                print("✅ PDF generation successful")
                print(f"   PDF Size: {pdf_size:,} bytes")
                print(f"   Content Type: {content_type}")
                
                # Save PDF for inspection
                filename = f"test_webrtc_integration_{claim_number}.pdf"
                with open(filename, 'wb') as f:
                    f.write(response.content)
                print(f"   PDF saved as: {filename}")
                
                return True
            else:
                print(f"❌ Response is not PDF. Content-Type: {content_type}")
                return False
        elif response.status_code == 404:
            print("ℹ️  Claim not found")
            return False
        else:
            print(f"❌ PDF generation failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
        return False

def main():
    print("WebRTC API Integration Test")
    print("=" * 50)
    print("This test verifies that the PDF API now fetches rich data")
    print("from the WebRTC media API instead of empty database results.\n")
    
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/api/health", timeout=5)
        if response.status_code != 200:
            print("❌ Backend server is not responding properly")
            return
    except requests.exceptions.RequestException:
        print("❌ Cannot connect to backend server. Make sure it's running on localhost:5000")
        return
    
    # Test WebRTC API directly
    webrtc_data = test_webrtc_media_api()
    
    if webrtc_data:
        # Test claim preview
        preview_success = test_claim_preview_with_webrtc()
        
        # Test PDF generation
        pdf_success = test_pdf_generation_with_webrtc()
        
        print("\n" + "=" * 50)
        print("Test Results Summary")
        print("=" * 50)
        print(f"WebRTC API: {'✅ Working' if webrtc_data else '❌ Failed'}")
        print(f"Claim Preview: {'✅ Working' if preview_success else '❌ Failed'}")
        print(f"PDF Generation: {'✅ Working' if pdf_success else '❌ Failed'}")
        
        if webrtc_data and preview_success and pdf_success:
            print("\n🎉 All tests passed! WebRTC integration is working correctly.")
            print("The PDF API now fetches rich data from the WebRTC media API.")
        else:
            print("\n⚠️  Some tests failed. Check the output above for details.")
    else:
        print("\n❌ WebRTC API test failed. Cannot proceed with other tests.")

if __name__ == "__main__":
    main()
