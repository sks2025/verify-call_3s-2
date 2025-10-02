#!/usr/bin/env python3
"""
Test script for PDF generation API
This script tests the new PDF generation functionality that fetches data directly from the database.
"""

import requests
import json
import os
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8000/api"
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "")

def test_pdf_status_endpoint(claim_number):
    """Test the PDF status endpoint"""
    print(f"\n🔍 Testing PDF status for claim: {claim_number}")
    
    url = f"{BASE_URL}/claims/{claim_number}/pdf/status"
    
    try:
        response = requests.get(url)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ PDF Status Check Successful")
            print(f"   Claim exists: {data.get('claim_exists', False)}")
            print(f"   Claim status: {data.get('claim_status', 'Unknown')}")
            print(f"   Can generate PDF: {data.get('can_generate_pdf', False)}")
            print(f"   Available data:")
            for key, value in data.get('data_available', {}).items():
                print(f"     - {key}: {value}")
            print(f"   Data counts:")
            for key, value in data.get('counts', {}).items():
                print(f"     - {key}: {value}")
            return True
        else:
            print(f"❌ PDF Status Check Failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ PDF Status Check Error: {str(e)}")
        return False


def test_pdf_generation_download(claim_number):
    """Test PDF generation and download"""
    print(f"\n📄 Testing PDF generation and download for claim: {claim_number}")
    
    url = f"{BASE_URL}/claims/{claim_number}/pdf"
    params = {}
    
    if GOOGLE_MAPS_API_KEY:
        params['google_api_key'] = GOOGLE_MAPS_API_KEY
    
    try:
        response = requests.get(url, params=params)
        
        if response.status_code == 200:
            # Save the PDF file
            filename = f"claim_report_{claim_number}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            with open(filename, 'wb') as f:
                f.write(response.content)
            
            print(f"✅ PDF Generation Successful")
            print(f"   File saved as: {filename}")
            print(f"   File size: {len(response.content)} bytes")
            print(f"   Content type: {response.headers.get('content-type', 'Unknown')}")
            return True
        else:
            print(f"❌ PDF Generation Failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ PDF Generation Error: {str(e)}")
        return False


def test_pdf_preview(claim_number):
    """Test PDF preview endpoint"""
    print(f"\n👁️ Testing PDF preview for claim: {claim_number}")
    
    url = f"{BASE_URL}/claims/{claim_number}/pdf/preview"
    params = {}
    
    if GOOGLE_MAPS_API_KEY:
        params['google_api_key'] = GOOGLE_MAPS_API_KEY
    
    try:
        response = requests.get(url, params=params)
        
        if response.status_code == 200:
            print(f"✅ PDF Preview Successful")
            print(f"   File size: {len(response.content)} bytes")
            print(f"   Content type: {response.headers.get('content-type', 'Unknown')}")
            print(f"   Content disposition: {response.headers.get('content-disposition', 'Unknown')}")
            return True
        else:
            print(f"❌ PDF Preview Failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ PDF Preview Error: {str(e)}")
        return False


def test_list_claims():
    """Test listing available claims"""
    print(f"\n📋 Testing claims listing")
    
    url = f"{BASE_URL}/claims"
    
    try:
        response = requests.get(url)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Claims listing successful")
            print(f"   Found {len(data)} claims")
            
            if data:
                print("   Available claims:")
                for claim in data[:5]:  # Show first 5 claims
                    print(f"     - {claim.get('claim_number', 'Unknown')} (Status: {claim.get('status', 'Unknown')})")
                
                if len(data) > 5:
                    print(f"     ... and {len(data) - 5} more claims")
                
                return data[0].get('claim_number') if data else None
            else:
                print("   No claims found")
                return None
        else:
            print(f"❌ Claims listing failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Claims listing error: {str(e)}")
        return None


def main():
    """Main test function"""
    print("🚀 Starting PDF Generation API Tests")
    print(f"   Base URL: {BASE_URL}")
    print(f"   Google Maps API Key: {'Set' if GOOGLE_MAPS_API_KEY else 'Not set'}")
    
    # Test claims listing first
    test_claim_number = test_list_claims()
    
    if not test_claim_number:
        print("\n❌ No claims available for testing. Please create a claim first.")
        return
    
    print(f"\n🎯 Using claim number for testing: {test_claim_number}")
    
    # Test PDF status
    status_success = test_pdf_status_endpoint(test_claim_number)
    
    # Test PDF generation
    if status_success:
        download_success = test_pdf_generation_download(test_claim_number)
        preview_success = test_pdf_preview(test_claim_number)
        
        print(f"\n📊 Test Results Summary:")
        print(f"   PDF Status Check: {'✅ Pass' if status_success else '❌ Fail'}")
        print(f"   PDF Download: {'✅ Pass' if download_success else '❌ Fail'}")
        print(f"   PDF Preview: {'✅ Pass' if preview_success else '❌ Fail'}")
        
        if status_success and download_success and preview_success:
            print(f"\n🎉 All PDF generation tests passed!")
        else:
            print(f"\n⚠️ Some tests failed. Check the logs above for details.")
    else:
        print(f"\n❌ Cannot proceed with PDF generation tests due to status check failure.")


if __name__ == "__main__":
    main()
