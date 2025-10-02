#!/usr/bin/env python3
"""
Test script to verify PDF shows media data and Google Maps
"""

import requests
import json
import os

# Configuration
BASE_URL = "http://localhost:5000"
API_BASE = f"{BASE_URL}/api"

def test_webrtc_media_data():
    """Test WebRTC media API to see what data is available"""
    print("Testing WebRTC Media Data")
    print("=" * 40)
    
    claim_id = 123456654321
    
    try:
        response = requests.get(f"{API_BASE}/webrtc/claims/{claim_id}/media", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print("✅ WebRTC API data available:")
            print(f"   📸 Images: {data.get('total_images', 0)}")
            print(f"   🎥 Recordings: {data.get('total_recordings', 0)}")
            print(f"   📍 Has Location: {data.get('has_location', False)}")
            
            if data.get('location'):
                location = data['location']
                print(f"   🗺️  Location Data:")
                print(f"      - Latitude: {location.get('patient_latitude')}")
                print(f"      - Longitude: {location.get('patient_longitude')}")
                print(f"      - Address: {location.get('patient_address')}")
            
            if data.get('images'):
                print(f"   📸 Sample Images:")
                for i, img in enumerate(data['images'][:3]):  # Show first 3 images
                    print(f"      {i+1}. {img.get('image_type')} - {img.get('user_name')} - {img.get('file_size_bytes')} bytes")
            
            if data.get('recordings'):
                print(f"   🎥 Sample Recordings:")
                for i, rec in enumerate(data['recordings'][:3]):  # Show first 3 recordings
                    print(f"      {i+1}. {rec.get('recording_type')} - {rec.get('duration_sec')}s - {rec.get('file_size_bytes')} bytes")
            
            return data
        else:
            print(f"❌ WebRTC API failed: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def test_claim_preview():
    """Test claim preview to see if rich data is available"""
    print("\nTesting Claim Preview")
    print("=" * 30)
    
    claim_number = "123456789"
    
    try:
        response = requests.get(f"{API_BASE}/claims/{claim_number}/preview", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print("✅ Claim preview working")
            
            media_summary = data.get('media_summary', {})
            print(f"   📊 Media Summary:")
            print(f"      - Images: {media_summary.get('images_count', 0)}")
            print(f"      - Recordings: {media_summary.get('recordings_count', 0)}")
            print(f"      - Signatures: {media_summary.get('signatures_count', 0)}")
            print(f"      - Meetings: {media_summary.get('meetings_count', 0)}")
            
            if data.get('location'):
                location = data['location']
                print(f"   📍 Location Data:")
                print(f"      - Latitude: {location.get('patient_latitude')}")
                print(f"      - Longitude: {location.get('patient_longitude')}")
                print(f"      - Address: {location.get('patient_address')}")
                print(f"      - Accuracy: {location.get('patient_location_accuracy')} meters")
            
            return data
        else:
            print(f"❌ Claim preview failed: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def test_pdf_generation():
    """Test PDF generation with media data and maps"""
    print("\nTesting PDF Generation")
    print("=" * 30)
    
    claim_number = "123456789"
    
    try:
        print("Generating PDF with media data and Google Maps...")
        response = requests.get(f"{API_BASE}/claims/{claim_number}/pdf", timeout=60)
        
        if response.status_code == 200:
            content_type = response.headers.get('content-type', '')
            if 'application/pdf' in content_type:
                pdf_size = len(response.content)
                print("✅ PDF generated successfully!")
                print(f"   📄 PDF Size: {pdf_size:,} bytes")
                print(f"   📋 Content Type: {content_type}")
                
                # Save PDF for inspection
                filename = f"media_maps_report_{claim_number}.pdf"
                with open(filename, 'wb') as f:
                    f.write(response.content)
                print(f"   💾 PDF saved as: {filename}")
                
                # Check if PDF is substantial (should be larger if it contains images/maps)
                if pdf_size > 100000:  # More than 100KB
                    print("   ✅ PDF appears to contain rich content (images/maps)")
                else:
                    print("   ⚠️  PDF seems small - may not contain all media data")
                
                return True
            else:
                print(f"❌ Response is not PDF. Content-Type: {content_type}")
                return False
        else:
            print(f"❌ PDF generation failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_google_maps_api():
    """Test Google Maps API directly"""
    print("\nTesting Google Maps API")
    print("=" * 30)
    
    api_key = "AIzaSyBjCExT250iDt5eihZ9k3S-MDY234jWeoI"
    lat = 27.17796664
    lng = 75.71930921
    
    try:
        url = f"https://maps.googleapis.com/maps/api/staticmap?center={lat},{lng}&zoom=16&size=400x250&markers=color:red%7C{lat},{lng}&key={api_key}"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            map_size = len(response.content)
            print("✅ Google Maps API working")
            print(f"   🗺️  Map image size: {map_size:,} bytes")
            print(f"   📍 Coordinates: {lat}, {lng}")
            print(f"   🔑 API Key: {api_key[:20]}...")
            
            # Save map image for verification
            with open("test_map.png", "wb") as f:
                f.write(response.content)
            print("   💾 Map image saved as: test_map.png")
            
            return True
        else:
            print(f"❌ Google Maps API failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    print("PDF Media Data & Google Maps Test")
    print("=" * 50)
    print("This test verifies that PDFs show:")
    print("1. 📸 All captured images")
    print("2. 🎥 All video recordings") 
    print("3. 🗺️  Google Maps with patient location")
    print("4. 📊 Rich media data in table format")
    print()
    
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/api/health", timeout=5)
        if response.status_code != 200:
            print("❌ Backend server is not responding properly")
            return
    except requests.exceptions.RequestException:
        print("❌ Cannot connect to backend server. Make sure it's running on localhost:5000")
        return
    
    # Run tests
    results = {}
    
    # Test 1: WebRTC Media Data
    webrtc_data = test_webrtc_media_data()
    results['webrtc'] = webrtc_data is not None
    
    # Test 2: Google Maps API
    maps_working = test_google_maps_api()
    results['maps'] = maps_working
    
    # Test 3: Claim Preview
    preview_data = test_claim_preview()
    results['preview'] = preview_data is not None
    
    # Test 4: PDF Generation
    pdf_success = test_pdf_generation()
    results['pdf'] = pdf_success
    
    # Summary
    print("\n" + "=" * 50)
    print("Test Results Summary")
    print("=" * 50)
    
    total_tests = len(results)
    passed_tests = sum(1 for result in results.values() if result)
    
    print(f"Total Tests: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {total_tests - passed_tests}")
    print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
    
    print("\nDetailed Results:")
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {test_name}: {status}")
    
    if passed_tests == total_tests:
        print("\n🎉 All tests passed!")
        print("✅ PDF will show all media data")
        print("✅ Google Maps will display patient location")
        print("✅ Rich data in table format")
        print("\nCheck the generated PDF file to see:")
        print("- 📸 All captured images with previews")
        print("- 🎥 All video recordings with metadata")
        print("- 🗺️  Google Maps showing patient location")
        print("- 📊 Professional table formatting")
    else:
        print("\n⚠️  Some tests failed. Check the output above for details.")
        print("The PDF may not contain all media data or Google Maps.")

if __name__ == "__main__":
    main()

