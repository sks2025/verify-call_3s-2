#!/bin/bash

echo "=========================================="
echo "PDF Generation with Download URLs Test"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if backend is running
echo "1. Checking backend status..."
if curl -s http://localhost:5000/api/pdf/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Backend is running${NC}"
else
    echo -e "${RED}✗ Backend is NOT running!${NC}"
    echo ""
    echo "Please start backend:"
    echo "  cd backend"
    echo "  uvicorn app.main:app --reload --port 5000"
    exit 1
fi

echo ""
echo "2. Generating PDF for CLAIM001..."
echo "   Watch backend terminal for DEBUG logs!"
echo ""

# Generate PDF and save
curl -X GET "http://localhost:5000/api/pdf/claim/CLAIM001/report" \
  -H "Accept: application/pdf" \
  --output test_claim_report.pdf \
  2>&1 | grep -v "%" || true

if [ -f "test_claim_report.pdf" ]; then
    FILE_SIZE=$(ls -lh test_claim_report.pdf | awk '{print $5}')
    echo -e "${GREEN}✓ PDF generated successfully!${NC}"
    echo "  File: test_claim_report.pdf"
    echo "  Size: $FILE_SIZE"
    echo ""
    echo "=========================================="
    echo "IMPORTANT: Check Backend Terminal!"
    echo "=========================================="
    echo ""
    echo "In backend terminal, you should see:"
    echo ""
    echo -e "${YELLOW}Expected DEBUG logs:${NC}"
    echo "  DEBUG: Fetching data for claim_id: X, claim_number: CLAIM001"
    echo "  DEBUG: Found X images"
    echo "    - Image ID: 1, Type: doctor_selfie, Download URL: http://..."
    echo "  DEBUG: Found X S3 recordings + Y meeting videos = Z total"
    echo "    - Recording ID: 1, Type: s3_recording, Download URL: http://..."
    echo "  DEBUG: Processing PDF with X images and Y recordings"
    echo "  DEBUG: Adding X images to PDF"
    echo "    DEBUG: Adding image 1 to PDF with URL: http://..."
    echo "  DEBUG: Adding Y recordings to PDF"
    echo "    DEBUG: Adding recording 1 to PDF with URL: http://..."
    echo ""
    echo -e "${YELLOW}If you see:${NC}"
    echo "  DEBUG: Found 0 images"
    echo "  DEBUG: Found 0 recordings"
    echo ""
    echo -e "${RED}➜ Database में data नहीं है!${NC}"
    echo "  Solution: पहले media upload करें"
    echo ""
    echo "=========================================="
    echo "Opening PDF..."
    echo "=========================================="
    echo ""
    
    # Open PDF based on OS
    if [[ "$OSTYPE" == "darwin"* ]]; then
        open test_claim_report.pdf
        echo "PDF opened in default viewer"
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        xdg-open test_claim_report.pdf 2>/dev/null
        echo "PDF opened in default viewer"
    else
        echo "Please open: test_claim_report.pdf"
    fi
    
    echo ""
    echo -e "${GREEN}✓ Check करें:${NC}"
    echo "  1. PDF में Images section है?"
    echo "  2. Download URL column में blue links दिख रहे हैं?"
    echo "  3. URLs पूरे दिख रहे हैं (truncated नहीं)?"
    echo "  4. Recordings section है?"
    echo "  5. Recording URLs भी दिख रहे हैं?"
    
else
    echo -e "${RED}✗ PDF generation failed!${NC}"
    echo "Check backend logs for errors"
fi

echo ""
