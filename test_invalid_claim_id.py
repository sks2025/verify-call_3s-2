#!/usr/bin/env python3
"""
Test script to verify claim_id not found error handling
"""

import requests
import sys

def test_invalid_claim_id():
    """Test with an invalid claim_id that doesn't exist"""
    
    # Use a very large claim_id that likely doesn't exist
    invalid_claim_id = 999999999
    
    print(f"\n{'='*60}")
    print(f"Testing Invalid Claim ID Error Handling")
    print(f"{'='*60}\n")
    
    # Test 1: WebRTC Media Endpoint
    print(f"[1] Testing WebRTC Media Endpoint with invalid claim_id: {invalid_claim_id}")
    url = f"http://localhost:5000/api/webrtc/claims/{invalid_claim_id}/media"
    print(f"URL: {url}\n")
    
    try:
        response = requests.get(url, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 404:
            data = response.json()
            print(f"✅ CORRECT! Got 404 error as expected")
            print(f"   Error Message: {data.get('detail')}\n")
        else:
            print(f"❌ UNEXPECTED! Expected 404 but got {response.status_code}")
            print(f"   Response: {response.text}\n")
            
    except Exception as e:
        print(f"❌ ERROR: {e}\n")
    
    # Test 2: PDF Generation with invalid claim_number
    print(f"\n[2] Testing PDF Generation with invalid claim_number")
    invalid_claim_number = "999999999"
    url = f"http://localhost:5000/api/claims/{invalid_claim_number}/pdf"
    print(f"URL: {url}\n")
    
    try:
        response = requests.get(url, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 404:
            data = response.json()
            print(f"✅ CORRECT! Got 404 error as expected")
            print(f"   Error Message: {data.get('detail')}\n")
        else:
            print(f"❌ UNEXPECTED! Expected 404 but got {response.status_code}")
            print(f"   Response: {response.text}\n")
            
    except Exception as e:
        print(f"❌ ERROR: {e}\n")
    
    print(f"{'='*60}")
    print(f"Test Complete!")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    test_invalid_claim_id()
