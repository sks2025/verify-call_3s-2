#!/bin/bash

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}================================================${NC}"
echo -e "${BLUE}  PDF Claim ID Debug Test${NC}"
echo -e "${BLUE}================================================${NC}"
echo ""

# Default claim number
CLAIM_NUMBER="${1:-123456654321}"

echo -e "${YELLOW}Testing with claim_number: ${CLAIM_NUMBER}${NC}"
echo ""

# Check if backend is running
echo -e "${BLUE}[1/4] Checking if backend is running...${NC}"
if curl -s http://localhost:5000/docs > /dev/null; then
    echo -e "${GREEN}✅ Backend is running${NC}"
else
    echo -e "${RED}❌ Backend is NOT running!${NC}"
    echo -e "${YELLOW}Please start backend first:${NC}"
    echo "  cd backend && python -m uvicorn app.main:app --reload --port 5000"
    exit 1
fi
echo ""

# Check if claim exists
echo -e "${BLUE}[2/4] Checking if claim exists...${NC}"
CLAIM_RESPONSE=$(curl -s http://localhost:5000/api/claims/${CLAIM_NUMBER})
if echo "$CLAIM_RESPONSE" | grep -q "\"id\""; then
    CLAIM_ID=$(echo "$CLAIM_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('id', 'Unknown'))")
    echo -e "${GREEN}✅ Claim found! (ID: ${CLAIM_ID})${NC}"
else
    echo -e "${RED}❌ Claim NOT found!${NC}"
    echo "Response: $CLAIM_RESPONSE"
    exit 1
fi
echo ""

# Test WebRTC media endpoint
echo -e "${BLUE}[3/4] Testing WebRTC media endpoint...${NC}"
WEBRTC_RESPONSE=$(curl -s http://localhost:5000/api/webrtc/claims/${CLAIM_ID}/media)
if echo "$WEBRTC_RESPONSE" | grep -q "images"; then
    echo -e "${GREEN}✅ WebRTC endpoint working${NC}"
    echo "Response: $WEBRTC_RESPONSE" | head -c 200
    echo "..."
else
    echo -e "${YELLOW}⚠️  WebRTC endpoint may have issues${NC}"
    echo "Response: $WEBRTC_RESPONSE"
fi
echo ""

# Test PDF generation
echo -e "${BLUE}[4/4] Testing PDF generation...${NC}"
HTTP_CODE=$(curl -s -o "test_claim_${CLAIM_NUMBER}.pdf" -w "%{http_code}" "http://localhost:5000/api/claims/${CLAIM_NUMBER}/pdf")

if [ "$HTTP_CODE" = "200" ]; then
    FILE_SIZE=$(wc -c < "test_claim_${CLAIM_NUMBER}.pdf")
    echo -e "${GREEN}✅ PDF generated successfully!${NC}"
    echo -e "   File: test_claim_${CLAIM_NUMBER}.pdf"
    echo -e "   Size: ${FILE_SIZE} bytes"
else
    echo -e "${RED}❌ PDF generation failed! (HTTP ${HTTP_CODE})${NC}"
    cat "test_claim_${CLAIM_NUMBER}.pdf"
    rm "test_claim_${CLAIM_NUMBER}.pdf" 2>/dev/null
fi
echo ""

echo -e "${BLUE}================================================${NC}"
echo -e "${YELLOW}📝 Check backend logs for DEBUG messages:${NC}"
echo -e "   Look for: ${GREEN}'DEBUG: Fetching claim data'${NC}"
echo -e "   Look for: ${GREEN}'DEBUG: Found claim with ID'${NC}"
echo -e "   Look for: ${GREEN}'DEBUG: Fetching WebRTC media'${NC}"
echo -e "${BLUE}================================================${NC}"
echo ""
