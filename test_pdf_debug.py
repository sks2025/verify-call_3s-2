#!/usr/bin/env python3
"""
Test script to debug PDF generation with claim_id
Usage: python test_pdf_debug.py
"""

import requests
import sys

def test_pdf_endpoint(claim_number):
    """Test the PDF endpoint with debug output"""
    
    print(f"\n{'='*60}")
    print(f"Testing PDF Generation for Claim: {claim_number}")
    print(f"{'='*60}\n")
    
    # Test URL
    url = f"http://localhost:5000/api/claims/{claim_number}/pdf"
    print(f"📍 Making request to: {url}\n")
    
    try:
        # Make the request
        response = requests.get(url, timeout=60)
        
        print(f"✅ Response Status Code: {response.status_code}")
        print(f"📄 Response Headers:")
        for key, value in response.headers.items():
            print(f"   {key}: {value}")
        
        if response.status_code == 200:
            # Save the PDF
            filename = f"test_claim_{claim_number}.pdf"
            with open(filename, 'wb') as f:
                f.write(response.content)
            print(f"\n✅ SUCCESS! PDF saved as: {filename}")
            print(f"📊 PDF Size: {len(response.content)} bytes")
            
        elif response.status_code == 404:
            print(f"\n❌ ERROR: Claim {claim_number} not found!")
            print(f"Response: {response.text}")
            
        else:
            print(f"\n❌ ERROR: Unexpected status code")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print(f"\n❌ CONNECTION ERROR: Backend server not running at http://localhost:5000")
        print(f"Please start the backend server first!")
        
    except requests.exceptions.Timeout:
        print(f"\n❌ TIMEOUT ERROR: Request took too long")
        
    except Exception as e:
        print(f"\n❌ UNEXPECTED ERROR: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()

def test_webrtc_endpoint(claim_id):
    """Test the WebRTC media endpoint directly"""
    
    print(f"\n{'='*60}")
    print(f"Testing WebRTC Media Endpoint for Claim ID: {claim_id}")
    print(f"{'='*60}\n")
    
    url = f"http://localhost:5000/api/webrtc/claims/{claim_id}/media"
    print(f"📍 Making request to: {url}\n")
    
    try:
        response = requests.get(url, timeout=30)
        
        print(f"Response Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ SUCCESS - Media Data Received:")
            print(f"   Images: {data.get('total_images', 0)}")
            print(f"   Recordings: {data.get('total_recordings', 0)}")
            print(f"   Has Location: {data.get('has_location', False)}")
            print(f"\n   Full Response: {data}")
            
        elif response.status_code == 404:
            error_data = response.json()
            print(f"❌ CLAIM ID NOT FOUND!")
            print(f"   Error Detail: {error_data.get('detail', 'Unknown error')}")
            print(f"\n   Full Response: {error_data}")
            
        else:
            print(f"❌ ERROR: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ ERROR: {type(e).__name__}: {e}")

def check_claim_exists(claim_number):
    """Check if claim exists in database"""
    
    print(f"\n{'='*60}")
    print(f"Checking if Claim Exists: {claim_number}")
    print(f"{'='*60}\n")
    
    # Try to get claim details
    url = f"http://localhost:5000/api/claims/{claim_number}"
    print(f"📍 Making request to: {url}\n")
    
    try:
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            claim_data = response.json()
            print(f"✅ Claim Found!")
            print(f"   Claim ID: {claim_data.get('id')}")
            print(f"   Claim Number: {claim_data.get('claim_number')}")
            print(f"\n   Full Data: {claim_data}")
            return claim_data.get('id')
        else:
            print(f"❌ Claim NOT found (Status: {response.status_code})")
            print(f"Response: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ ERROR: {type(e).__name__}: {e}")
        return None

if __name__ == "__main__":
    # Default claim number
    claim_number = "123456654321"
    
    # Allow command line argument
    if len(sys.argv) > 1:
        claim_number = sys.argv[1]
    
    print(f"\n🔍 PDF Generation Debug Tool")
    print(f"Testing with claim_number: {claim_number}\n")
    
    # Step 1: Check if claim exists
    claim_id = check_claim_exists(claim_number)
    
    # Step 2: If claim exists, test WebRTC endpoint
    if claim_id:
        test_webrtc_endpoint(claim_id)
    
    # Step 3: Test PDF generation
    test_pdf_endpoint(claim_number)
    
    print(f"\n{'='*60}")
    print(f"Debug Test Complete!")
    print(f"{'='*60}\n")
    
    # Instructions
    print("\n📝 Check the backend server logs for DEBUG messages:")
    print("   - Look for: 'DEBUG: Fetching claim data for claim_number'")
    print("   - Look for: 'DEBUG: Found claim with ID'")
    print("   - Look for: 'DEBUG: Fetching WebRTC media from URL'")
    print("   - Look for: 'DEBUG: WebRTC API Response Status'")
    print("\n   These will show you exactly what's happening!\n")
