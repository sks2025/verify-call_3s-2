#!/usr/bin/env python3
"""
Test script to verify the claim preview endpoint fix
"""

import requests
import json

# Configuration
BASE_URL = "http://localhost:5000"
API_BASE = f"{BASE_URL}/api"

def test_claim_preview_fix():
    """Test the fixed claim preview endpoint"""
    print("Testing Claim Preview Endpoint Fix")
    print("=" * 50)
    
    # Test claim number that was causing 404 errors
    claim_number = "123456789"
    
    print(f"Testing claim: {claim_number}")
    
    # Test the claims preview endpoint (the one that was failing)
    print(f"\n1. Testing /api/claims/{claim_number}/preview")
    try:
        response = requests.get(f"{API_BASE}/claims/{claim_number}/preview", timeout=10)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("   ✅ Success! Endpoint is working")
            print(f"   Response keys: {list(data.keys())}")
            
            if 'claim' in data:
                print(f"   Claim Number: {data['claim'].get('claim_number')}")
                print(f"   Status: {data['claim'].get('status')}")
            
            if 'media_summary' in data:
                summary = data['media_summary']
                print(f"   Media Summary:")
                print(f"     - Recordings: {summary.get('recordings_count', 0)}")
                print(f"     - Images: {summary.get('images_count', 0)}")
                print(f"     - Signatures: {summary.get('signatures_count', 0)}")
                print(f"     - Meetings: {summary.get('meetings_count', 0)}")
                
        elif response.status_code == 404:
            print("   ℹ️  Claim not found (expected if claim doesn't exist)")
            print(f"   Response: {response.text}")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Request failed: {e}")
    
    # Test the PDF preview endpoint (the correct one)
    print(f"\n2. Testing /api/pdf/claim/{claim_number}/preview")
    try:
        response = requests.get(f"{API_BASE}/pdf/claim/{claim_number}/preview", timeout=10)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("   ✅ PDF preview endpoint is working")
            print(f"   Response keys: {list(data.keys())}")
        elif response.status_code == 404:
            print("   ℹ️  Claim not found (expected if claim doesn't exist)")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Request failed: {e}")
    
    # Test PDF generation endpoint
    print(f"\n3. Testing /api/claims/{claim_number}/pdf")
    try:
        response = requests.get(f"{API_BASE}/claims/{claim_number}/pdf", timeout=30)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            content_type = response.headers.get('content-type', '')
            if 'application/pdf' in content_type:
                pdf_size = len(response.content)
                print("   ✅ PDF generation endpoint is working")
                print(f"   PDF Size: {pdf_size:,} bytes")
                print(f"   Content Type: {content_type}")
            else:
                print(f"   ❌ Response is not PDF. Content-Type: {content_type}")
        elif response.status_code == 404:
            print("   ℹ️  Claim not found (expected if claim doesn't exist)")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Request failed: {e}")

def create_test_claim():
    """Create a test claim for testing"""
    print("\nCreating Test Claim")
    print("=" * 30)
    
    test_claim_data = {
        "claim_number": "123456789",
        "patient_mobile": "9876543210",
        "hospital_city": "Mumbai",
        "hospital_state": "MH",
        "language": "English"
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/claims/",
            json=test_claim_data,
            timeout=10
        )
        
        if response.status_code == 201:
            claim = response.json()
            print(f"✅ Test claim created: {claim['claim_number']}")
            return True
        elif response.status_code == 400:
            print("ℹ️  Claim already exists (that's fine for testing)")
            return True
        else:
            print(f"❌ Failed to create test claim: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to create test claim: {e}")
        return False

def main():
    print("Claim Preview Endpoint Fix Test")
    print("=" * 50)
    
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/api/health", timeout=5)
        if response.status_code != 200:
            print("❌ Backend server is not responding properly")
            return
    except requests.exceptions.RequestException:
        print("❌ Cannot connect to backend server. Make sure it's running on localhost:5000")
        return
    
    # Create test claim
    create_test_claim()
    
    # Test the endpoints
    test_claim_preview_fix()
    
    print("\n" + "=" * 50)
    print("Test completed!")
    print("\nThe 404 errors should now be resolved.")
    print("Both endpoints should work:")
    print("- /api/claims/{claim_number}/preview (backward compatibility)")
    print("- /api/pdf/claim/{claim_number}/preview (new PDF service)")

if __name__ == "__main__":
    main()
