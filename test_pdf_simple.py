#!/usr/bin/env python3
"""
Simple test script for PDF API
Quick test to verify PDF generation is working
"""

import requests
import json

# Configuration
BASE_URL = "http://localhost:5000"
PDF_BASE = f"{BASE_URL}/api/pdf"

def test_pdf_health():
    """Test PDF service health"""
    print("Testing PDF service health...")
    try:
        response = requests.get(f"{PDF_BASE}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ PDF service is healthy")
            print(f"   Google Maps API configured: {data.get('google_maps_api_configured')}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_pdf_generation(claim_number="CLM001"):
    """Test PDF generation"""
    print(f"Testing PDF generation for claim: {claim_number}")
    try:
        response = requests.get(f"{PDF_BASE}/claim/{claim_number}/report", timeout=30)
        if response.status_code == 200:
            pdf_size = len(response.content)
            print(f"✅ PDF generated successfully")
            print(f"   Size: {pdf_size:,} bytes")
            
            # Save PDF
            filename = f"test_report_{claim_number}.pdf"
            with open(filename, 'wb') as f:
                f.write(response.content)
            print(f"   Saved as: {filename}")
            return True
        elif response.status_code == 404:
            print(f"ℹ️  Claim {claim_number} not found")
            return False
        else:
            print(f"❌ PDF generation failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    print("PDF API Simple Test")
    print("=" * 40)
    
    # Test health
    health_ok = test_pdf_health()
    
    if health_ok:
        # Test PDF generation
        test_pdf_generation()
    
    print("\nTest completed!")

if __name__ == "__main__":
    main()
