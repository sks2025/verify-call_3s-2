#!/usr/bin/env python3
"""
Test script to verify the database column fix
"""

import requests
import json

# Configuration
BASE_URL = "http://localhost:5000"
API_BASE = f"{BASE_URL}/api"

def test_database_fix():
    """Test that the database column error is fixed"""
    print("Testing Database Column Fix")
    print("=" * 40)
    
    # Test claim number
    claim_number = "123456789"
    
    print(f"Testing claim: {claim_number}")
    
    # Test the claims preview endpoint
    print(f"\n1. Testing /api/claims/{claim_number}/preview")
    try:
        response = requests.get(f"{API_BASE}/claims/{claim_number}/preview", timeout=10)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("   ✅ Success! No database column errors")
            print(f"   Response keys: {list(data.keys())}")
            
            if 'location' in data:
                location = data['location']
                print(f"   Location data:")
                print(f"     - Latitude: {location.get('patient_latitude')}")
                print(f"     - Longitude: {location.get('patient_longitude')}")
                print(f"     - Address: {location.get('patient_address')}")
                print(f"     - Accuracy: {location.get('patient_location_accuracy')}")
            
        elif response.status_code == 404:
            print("   ℹ️  Claim not found (expected if claim doesn't exist)")
        elif response.status_code == 500:
            print("   ❌ Server error - database column issue may still exist")
            print(f"   Response: {response.text}")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Request failed: {e}")
    
    # Test PDF generation
    print(f"\n2. Testing /api/claims/{claim_number}/pdf")
    try:
        response = requests.get(f"{API_BASE}/claims/{claim_number}/pdf", timeout=30)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            content_type = response.headers.get('content-type', '')
            if 'application/pdf' in content_type:
                pdf_size = len(response.content)
                print("   ✅ PDF generation successful - no database errors")
                print(f"   PDF Size: {pdf_size:,} bytes")
            else:
                print(f"   ❌ Response is not PDF. Content-Type: {content_type}")
        elif response.status_code == 404:
            print("   ℹ️  Claim not found (expected if claim doesn't exist)")
        elif response.status_code == 500:
            print("   ❌ Server error - database column issue may still exist")
            print(f"   Response: {response.text}")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Request failed: {e}")
    
    # Test PDF service directly
    print(f"\n3. Testing /api/pdf/claim/{claim_number}/preview")
    try:
        response = requests.get(f"{API_BASE}/pdf/claim/{claim_number}/preview", timeout=10)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("   ✅ PDF service working - no database errors")
        elif response.status_code == 404:
            print("   ℹ️  Claim not found (expected if claim doesn't exist)")
        elif response.status_code == 500:
            print("   ❌ Server error - database column issue may still exist")
            print(f"   Response: {response.text}")
        else:
            print(f"   ❌ Unexpected status code: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Request failed: {e}")

def main():
    print("Database Column Fix Test")
    print("=" * 30)
    print("This test verifies that the database column error is fixed.")
    print("The error was: 'column media_location_data.latitude does not exist'\n")
    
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
    test_database_fix()
    
    print("\n" + "=" * 40)
    print("Test completed!")
    print("\nIf you see 500 errors, you need to run the database migration:")
    print("1. Run: python3 backend/fix_media_location_table.py")
    print("2. Or run the SQL: psql -d your_database -f backend/fix_media_location_table.sql")

if __name__ == "__main__":
    main()
