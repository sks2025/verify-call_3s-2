#!/usr/bin/env python3
"""
Quick test to verify PDF generation with visible download URLs
"""

import requests
import sys

BASE_URL = "http://localhost:5000"

def test_pdf_urls(claim_number="CLAIM001"):
    print(f"\n{'='*60}")
    print(f"Testing PDF with Download URLs")
    print(f"Claim Number: {claim_number}")
    print(f"{'='*60}\n")
    
    # 1. Check backend health
    print("1. Checking backend health...")
    try:
        response = requests.get(f"{BASE_URL}/api/pdf/health", timeout=5)
        if response.status_code == 200:
            print("✓ Backend is running")
        else:
            print(f"✗ Backend health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Cannot connect to backend: {e}")
        print(f"  Make sure backend is running at {BASE_URL}")
        return False
    
    # 2. Preview data to see what's available
    print("\n2. Checking claim data...")
    try:
        response = requests.get(f"{BASE_URL}/api/pdf/claim/{claim_number}/preview", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Claim found!")
            print(f"  - Images: {data.get('media_summary', {}).get('images_count', 0)}")
            print(f"  - Recordings: {data.get('media_summary', {}).get('recordings_count', 0)}")
            print(f"  - Location: {'Yes' if data.get('location') else 'No'}")
        else:
            print(f"✗ Claim not found: {response.status_code}")
            print("  Please use a valid claim number")
            return False
    except Exception as e:
        print(f"✗ Error checking claim: {e}")
        return False
    
    # 3. Generate PDF
    print("\n3. Generating PDF with download URLs...")
    try:
        response = requests.get(
            f"{BASE_URL}/api/pdf/claim/{claim_number}/report",
            params={"include_images": True, "include_maps": True},
            timeout=30
        )
        
        if response.status_code == 200:
            filename = f"claim_report_{claim_number}_with_urls.pdf"
            with open(filename, 'wb') as f:
                f.write(response.content)
            
            print(f"✓ PDF generated successfully!")
            print(f"  - Filename: {filename}")
            print(f"  - Size: {len(response.content) / 1024:.1f} KB")
            print(f"\n  Open the PDF to see download URLs:")
            print(f"  - Image download URLs will be visible and clickable")
            print(f"  - Video download URLs will be visible and clickable")
            print(f"  - All URLs are in blue color with underline")
            
            # Show command to open PDF
            import platform
            if platform.system() == "Darwin":
                print(f"\n  To view: open {filename}")
            elif platform.system() == "Linux":
                print(f"\n  To view: xdg-open {filename}")
            else:
                print(f"\n  To view: start {filename}")
            
            return True
        else:
            print(f"✗ Error generating PDF: {response.status_code}")
            print(f"  Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ Error generating PDF: {e}")
        return False


if __name__ == "__main__":
    # Get claim number from command line or use default
    claim_number = sys.argv[1] if len(sys.argv) > 1 else "CLAIM001"
    
    success = test_pdf_urls(claim_number)
    
    print(f"\n{'='*60}")
    if success:
        print("✓ Test PASSED!")
        print("  Check the PDF - download URLs should be visible")
    else:
        print("✗ Test FAILED!")
    print(f"{'='*60}\n")
    
    sys.exit(0 if success else 1)
