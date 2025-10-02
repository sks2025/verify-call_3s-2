#!/bin/bash

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m'

CLAIM_NUMBER="${1:-123456654321}"

echo -e "${BOLD}${BLUE}======================================================================"
echo -e "🔍 CLAIM NUMBER → CLAIM ID CONVERSION TRACE"
echo -e "======================================================================${NC}"
echo ""

echo -e "${CYAN}Input: claim_number = '${CLAIM_NUMBER}'${NC}"
echo ""

# STEP 1: Get claim data
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BOLD}STEP 1: Fetch Claim by claim_number${NC}"
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "URL: ${CYAN}GET /api/claims/${CLAIM_NUMBER}${NC}"
echo ""

CLAIM_RESPONSE=$(curl -s "http://localhost:5000/api/claims/${CLAIM_NUMBER}")

if echo "$CLAIM_RESPONSE" | grep -q "\"id\""; then
    CLAIM_ID=$(echo "$CLAIM_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('id', 'Unknown'))" 2>/dev/null)
    CLAIM_NUM=$(echo "$CLAIM_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('claim_number', 'Unknown'))" 2>/dev/null)
    
    echo -e "${GREEN}✅ Claim Found in Database!${NC}"
    echo ""
    echo -e "   ${BOLD}claim.id${NC} (internal) = ${GREEN}${CLAIM_ID}${NC} ${CYAN}(integer - used for database queries)${NC}"
    echo -e "   ${BOLD}claim.claim_number${NC}  = ${GREEN}'${CLAIM_NUM}'${NC} ${CYAN}(string - user-facing)${NC}"
    echo ""
else
    echo -e "${RED}❌ Claim NOT found!${NC}"
    echo "Response: $CLAIM_RESPONSE"
    exit 1
fi

# STEP 2: Show WebRTC call
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BOLD}STEP 2: WebRTC API Call (using claim_id)${NC}"
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "URL: ${CYAN}GET /api/webrtc/claims/${CLAIM_ID}/media${NC}"
echo ""
echo -e "Parameter being sent: ${BOLD}claim_id = ${GREEN}${CLAIM_ID}${NC} ${CYAN}(NOT ${CLAIM_NUMBER})${NC}"
echo ""

# STEP 3: Get media
MEDIA_RESPONSE=$(curl -s "http://localhost:5000/api/webrtc/claims/${CLAIM_ID}/media")

if echo "$MEDIA_RESPONSE" | grep -q "\"claim_id\""; then
    TOTAL_IMAGES=$(echo "$MEDIA_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('total_images', 0))" 2>/dev/null)
    TOTAL_RECORDINGS=$(echo "$MEDIA_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('total_recordings', 0))" 2>/dev/null)
    HAS_LOCATION=$(echo "$MEDIA_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('has_location', False))" 2>/dev/null)
    
    echo -e "${GREEN}✅ WebRTC API Response Received!${NC}"
    echo ""
    echo -e "Response:"
    echo "$MEDIA_RESPONSE" | python3 -m json.tool 2>/dev/null | head -20
    echo ""
else
    echo -e "${RED}❌ WebRTC API Error!${NC}"
    echo "Response: $MEDIA_RESPONSE"
    exit 1
fi

# STEP 4: Summary
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BOLD}STEP 3: Media Summary${NC}"
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "   Total Images: ${BOLD}${TOTAL_IMAGES}${NC}"
echo -e "   Total Recordings: ${BOLD}${TOTAL_RECORDINGS}${NC}"
echo -e "   Has Location: ${BOLD}${HAS_LOCATION}${NC}"
echo ""

# FLOW DIAGRAM
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BOLD}📊 COMPLETE FLOW${NC}"
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "   ${CYAN}User Request:${NC}"
echo -e "   ${BOLD}/api/claims/${CLAIM_NUMBER}/pdf${NC}"
echo -e "              ${GREEN}↓${NC}"
echo -e "   ${CYAN}Database Lookup:${NC}"
echo -e "   ${BOLD}WHERE claim_number = '${CLAIM_NUMBER}'${NC}"
echo -e "              ${GREEN}↓${NC}"
echo -e "   ${CYAN}Found Claim:${NC}"
echo -e "   ${BOLD}claim_id = ${CLAIM_ID}${NC}"
echo -e "              ${GREEN}↓${NC}"
echo -e "   ${CYAN}WebRTC API Call:${NC}"
echo -e "   ${BOLD}/api/webrtc/claims/${CLAIM_ID}/media${NC}"
echo -e "              ${GREEN}↓${NC}"
echo -e "   ${CYAN}Database Queries:${NC}"
echo -e "   ${BOLD}WHERE claim_id = ${CLAIM_ID}${NC}"
echo -e "              ${GREEN}↓${NC}"
echo -e "   ${CYAN}Media Result:${NC}"
echo -e "   ${BOLD}Images: ${TOTAL_IMAGES}, Recordings: ${TOTAL_RECORDINGS}${NC}"
echo ""

# CONCLUSION
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BOLD}✅ CONCLUSION${NC}"
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

if [ "$TOTAL_IMAGES" = "0" ] && [ "$TOTAL_RECORDINGS" = "0" ]; then
    echo -e "${GREEN}✓ Claim Number → Claim ID Conversion: ${BOLD}WORKING CORRECTLY!${NC}"
    echo -e "  ${CYAN}'${CLAIM_NUMBER}' → ${CLAIM_ID}${NC}"
    echo ""
    echo -e "${GREEN}✓ WebRTC API: ${BOLD}RECEIVING CORRECT CLAIM_ID (${CLAIM_ID})!${NC}"
    echo ""
    echo -e "${RED}✗ Problem: ${BOLD}NO MEDIA in database for claim_id ${CLAIM_ID}${NC}"
    echo ""
    echo -e "${YELLOW}💡 Solutions:${NC}"
    echo -e "  1. Make a video call for claim '${CLAIM_NUMBER}'"
    echo -e "  2. Capture images during the call"
    echo -e "  3. Or use a different claim that has media"
else
    echo -e "${GREEN}✓ Claim Number → Claim ID Conversion: ${BOLD}WORKING!${NC}"
    echo -e "${GREEN}✓ WebRTC API: ${BOLD}WORKING!${NC}"
    echo -e "${GREEN}✓ Media Found: ${BOLD}YES!${NC}"
    echo ""
    echo -e "${GREEN}${BOLD}Everything is working correctly! ✓${NC}"
fi

echo ""
echo -e "${BOLD}${BLUE}======================================================================${NC}"
echo ""
