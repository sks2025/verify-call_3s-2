#!/usr/bin/env python3
"""
Comprehensive test script for PDF Generation API
Tests all PDF endpoints with various scenarios
"""

import requests
import json
import os
import sys
from datetime import datetime
import time

# Configuration
BASE_URL = "http://localhost:5000"
API_BASE = f"{BASE_URL}/api"
PDF_BASE = f"{API_BASE}/pdf"

# Test claim numbers (you can modify these based on your database)
TEST_CLAIM_NUMBERS = [
    "CLM001",
    "CLM002", 
    "CLM123456",
    "TEST_CLAIM_001"
]

def print_header(title):
    """Print a formatted header"""
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60)

def print_success(message):
    """Print success message"""
    print(f"✅ {message}")

def print_error(message):
    """Print error message"""
    print(f"❌ {message}")

def print_info(message):
    """Print info message"""
    print(f"ℹ️  {message}")

def test_pdf_health():
    """Test PDF service health endpoint"""
    print_header("Testing PDF Service Health")
    
    try:
        response = requests.get(f"{PDF_BASE}/health", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print_success("PDF service health check passed")
            print(f"   Status: {data.get('status')}")
            print(f"   Google Maps API configured: {data.get('google_maps_api_configured')}")
            print(f"   Available endpoints: {len(data.get('endpoints', []))}")
            return True
        else:
            print_error(f"Health check failed with status {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print_error(f"Failed to connect to PDF service: {e}")
        return False

def test_claim_preview(claim_number):
    """Test claim data preview endpoint"""
    print_header(f"Testing Claim Preview for {claim_number}")
    
    try:
        response = requests.get(f"{PDF_BASE}/claim/{claim_number}/preview", timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"Claim preview successful for {claim_number}")
            
            # Display preview data
            if 'claim' in data:
                claim_info = data['claim']
                print(f"   Claim Number: {claim_info.get('claim_number')}")
                print(f"   Patient Mobile: {claim_info.get('patient_mobile')}")
                print(f"   Status: {claim_info.get('status')}")
            
            if 'media_summary' in data:
                summary = data['media_summary']
                print(f"   Media Summary:")
                print(f"     - Recordings: {summary.get('recordings_count', 0)}")
                print(f"     - Images: {summary.get('images_count', 0)}")
                print(f"     - Signatures: {summary.get('signatures_count', 0)}")
                print(f"     - Meetings: {summary.get('meetings_count', 0)}")
            
            if 'location' in data:
                location = data['location']
                print(f"   Location: {location.get('patient_latitude')}, {location.get('patient_longitude')}")
            
            return True
            
        elif response.status_code == 404:
            print_info(f"Claim {claim_number} not found (expected for test data)")
            return False
        else:
            print_error(f"Preview failed with status {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print_error(f"Failed to preview claim {claim_number}: {e}")
        return False

def test_pdf_generation(claim_number, pdf_type="report"):
    """Test PDF generation endpoint"""
    print_header(f"Testing PDF Generation ({pdf_type}) for {claim_number}")
    
    try:
        endpoint = f"{PDF_BASE}/claim/{claim_number}/{pdf_type}"
        response = requests.get(endpoint, timeout=30)
        
        if response.status_code == 200:
            # Check if response is PDF
            content_type = response.headers.get('content-type', '')
            if 'application/pdf' in content_type:
                pdf_size = len(response.content)
                print_success(f"PDF generation successful for {claim_number}")
                print(f"   PDF Size: {pdf_size:,} bytes")
                print(f"   Content Type: {content_type}")
                
                # Save PDF to file for inspection
                filename = f"test_{pdf_type}_{claim_number}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                with open(filename, 'wb') as f:
                    f.write(response.content)
                print(f"   PDF saved as: {filename}")
                
                return True
            else:
                print_error(f"Response is not PDF. Content-Type: {content_type}")
                return False
                
        elif response.status_code == 404:
            print_info(f"Claim {claim_number} not found (expected for test data)")
            return False
        else:
            print_error(f"PDF generation failed with status {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print_error(f"Failed to generate PDF for {claim_number}: {e}")
        return False

def test_pdf_with_parameters(claim_number):
    """Test PDF generation with different parameters"""
    print_header(f"Testing PDF Generation with Parameters for {claim_number}")
    
    # Test with different parameter combinations
    test_cases = [
        {"include_images": True, "include_maps": True},
        {"include_images": False, "include_maps": True},
        {"include_images": True, "include_maps": False},
        {"include_images": False, "include_maps": False}
    ]
    
    success_count = 0
    
    for i, params in enumerate(test_cases, 1):
        print(f"\n   Test Case {i}: {params}")
        
        try:
            response = requests.get(
                f"{PDF_BASE}/claim/{claim_number}/report",
                params=params,
                timeout=30
            )
            
            if response.status_code == 200:
                pdf_size = len(response.content)
                print(f"     ✅ Success - PDF Size: {pdf_size:,} bytes")
                success_count += 1
            elif response.status_code == 404:
                print(f"     ℹ️  Claim not found (expected)")
            else:
                print(f"     ❌ Failed - Status: {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            print(f"     ❌ Error: {e}")
    
    print(f"\n   Parameter tests completed: {success_count}/{len(test_cases)} successful")
    return success_count > 0

def create_test_claim():
    """Create a test claim for PDF testing"""
    print_header("Creating Test Claim for PDF Testing")
    
    test_claim_data = {
        "claim_number": f"PDF_TEST_{int(time.time())}",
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
            print_success(f"Test claim created: {claim['claim_number']}")
            return claim['claim_number']
        else:
            print_error(f"Failed to create test claim: {response.status_code}")
            print(f"   Response: {response.text}")
            return None
            
    except requests.exceptions.RequestException as e:
        print_error(f"Failed to create test claim: {e}")
        return None

def test_api_endpoints():
    """Test all PDF API endpoints"""
    print_header("Testing All PDF API Endpoints")
    
    # Test health endpoint
    health_ok = test_pdf_health()
    
    # Create a test claim
    test_claim_number = create_test_claim()
    
    if test_claim_number:
        # Test preview endpoint
        preview_ok = test_claim_preview(test_claim_number)
        
        # Test PDF generation
        pdf_report_ok = test_pdf_generation(test_claim_number, "report")
        pdf_simple_ok = test_pdf_generation(test_claim_number, "simple")
        
        # Test with parameters
        params_ok = test_pdf_with_parameters(test_claim_number)
        
        return {
            "health": health_ok,
            "preview": preview_ok,
            "pdf_report": pdf_report_ok,
            "pdf_simple": pdf_simple_ok,
            "parameters": params_ok
        }
    else:
        print_info("Skipping claim-specific tests due to claim creation failure")
        return {"health": health_ok}

def test_existing_claims():
    """Test PDF generation with existing claims"""
    print_header("Testing PDF Generation with Existing Claims")
    
    success_count = 0
    total_tests = 0
    
    for claim_number in TEST_CLAIM_NUMBERS:
        print(f"\n   Testing claim: {claim_number}")
        total_tests += 1
        
        # Test preview
        if test_claim_preview(claim_number):
            success_count += 1
        
        # Test PDF generation
        if test_pdf_generation(claim_number, "report"):
            success_count += 1
    
    print(f"\n   Existing claims test completed: {success_count}/{total_tests * 2} successful")
    return success_count > 0

def main():
    """Main test function"""
    print_header("PDF API Comprehensive Test Suite")
    print(f"Testing against: {BASE_URL}")
    print(f"PDF API Base: {PDF_BASE}")
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/api/health", timeout=5)
        if response.status_code != 200:
            print_error("Backend server is not responding properly")
            sys.exit(1)
    except requests.exceptions.RequestException:
        print_error("Cannot connect to backend server. Make sure it's running on localhost:5000")
        sys.exit(1)
    
    # Run tests
    results = {}
    
    # Test API endpoints
    results.update(test_api_endpoints())
    
    # Test with existing claims
    results["existing_claims"] = test_existing_claims()
    
    # Summary
    print_header("Test Results Summary")
    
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
        print_success("All tests passed! PDF API is working correctly.")
        return 0
    else:
        print_error("Some tests failed. Check the output above for details.")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
