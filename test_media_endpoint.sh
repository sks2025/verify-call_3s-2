#!/bin/bash

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

CLAIM_ID="${1:-6}"

echo -e "${BLUE}================================================${NC}"
echo -e "${BLUE}  Testing Media Endpoint for Claim ID: ${CLAIM_ID}${NC}"
echo -e "${BLUE}================================================${NC}"
echo ""

# Test WebRTC media endpoint
echo -e "${YELLOW}[1] Testing WebRTC Media API...${NC}"
URL="http://localhost:5000/api/webrtc/claims/${CLAIM_ID}/media"
echo "URL: $URL"
echo ""

RESPONSE=$(curl -s "$URL")
STATUS=$(echo "$RESPONSE" | python3 -c "import sys, json; data=json.load(sys.stdin); print('OK' if 'claim_id' in data else 'ERROR')" 2>/dev/null || echo "ERROR")

if [ "$STATUS" = "OK" ]; then
    echo -e "${GREEN}✅ API Response OK${NC}"
    echo ""
    
    # Parse response
    TOTAL_IMAGES=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('total_images', 0))")
    TOTAL_RECORDINGS=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('total_recordings', 0))")
    HAS_LOCATION=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('has_location', False))")
    
    echo "📊 Media Summary:"
    echo "   Total Images: $TOTAL_IMAGES"
    echo "   Total Recordings: $TOTAL_RECORDINGS"
    echo "   Has Location: $HAS_LOCATION"
    echo ""
    
    if [ "$TOTAL_IMAGES" = "0" ] && [ "$TOTAL_RECORDINGS" = "0" ]; then
        echo -e "${RED}⚠️  NO MEDIA FOUND!${NC}"
        echo ""
        echo -e "${YELLOW}Possible Reasons:${NC}"
        echo "  1. No video call was made for this claim"
        echo "  2. No images were captured during video call"
        echo "  3. No recordings were saved"
        echo "  4. Media is in database but query is wrong"
        echo ""
        echo -e "${BLUE}💡 Next Steps:${NC}"
        echo "  1. Check database: python check_media_in_db.py $CLAIM_ID"
        echo "  2. Make a video call and capture images"
        echo "  3. Check backend logs for errors"
    else
        echo -e "${GREEN}✅ Media found in database!${NC}"
    fi
    
    echo ""
    echo -e "${BLUE}Full Response:${NC}"
    echo "$RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$RESPONSE"
    
else
    echo -e "${RED}❌ API Error${NC}"
    echo "Response: $RESPONSE"
fi

echo ""
echo -e "${BLUE}================================================${NC}"
echo -e "${YELLOW}📝 To check database directly:${NC}"
echo "   python check_media_in_db.py $CLAIM_ID"
echo -e "${BLUE}================================================${NC}"
echo ""
