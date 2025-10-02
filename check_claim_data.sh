#!/bin/bash

CLAIM_NUMBER="${1:-123456654321}"

echo "=========================================="
echo "Checking Data for Claim: $CLAIM_NUMBER"
echo "=========================================="
echo ""

# Get claim info
echo "1. Checking if claim exists..."
curl -s "http://localhost:5000/api/claims/by-number/$CLAIM_NUMBER" | python3 -m json.tool 2>/dev/null

echo ""
echo "2. Getting claim ID..."
CLAIM_ID=$(curl -s "http://localhost:5000/api/claims/by-number/$CLAIM_NUMBER" | python3 -c "import sys, json; print(json.load(sys.stdin)['id'])" 2>/dev/null)

if [ -z "$CLAIM_ID" ]; then
    echo "❌ Claim not found!"
    exit 1
fi

echo "✅ Claim ID: $CLAIM_ID"
echo ""

# Check media
echo "3. Checking media data..."
echo ""
curl -s "http://localhost:5000/api/webrtc/claims/$CLAIM_ID/media" | python3 -m json.tool 2>/dev/null

echo ""
echo "=========================================="
echo "Summary:"
echo "=========================================="
MEDIA_RESPONSE=$(curl -s "http://localhost:5000/api/webrtc/claims/$CLAIM_ID/media")
IMAGES_COUNT=$(echo "$MEDIA_RESPONSE" | python3 -c "import sys, json; print(len(json.load(sys.stdin).get('images', [])))" 2>/dev/null || echo "0")
RECORDINGS_COUNT=$(echo "$MEDIA_RESPONSE" | python3 -c "import sys, json; print(len(json.load(sys.stdin).get('recordings', [])))" 2>/dev/null || echo "0")

echo "Claim Number: $CLAIM_NUMBER"
echo "Claim ID: $CLAIM_ID"
echo "Total Images: $IMAGES_COUNT"
echo "Total Recordings: $RECORDINGS_COUNT"
echo ""

if [ "$IMAGES_COUNT" -eq "0" ] && [ "$RECORDINGS_COUNT" -eq "0" ]; then
    echo "❌ NO DATA FOUND!"
    echo ""
    echo "Solutions:"
    echo "1. Upload media via frontend video call"
    echo "2. Use WebRTC API to upload test data"
    echo "3. Check different claim number"
else
    echo "✅ Data found! PDF should work."
fi
