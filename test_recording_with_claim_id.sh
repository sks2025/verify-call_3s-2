#!/bin/bash

echo "🧪 Testing Video Recording with Claim ID..."
echo "=========================================="

# Test data
CLAIM_ID=123456
MEETING_ID="a104408c"
SAMPLE_VIDEO_DATA="dGVzdF92aWRlb19kYXRh"  # Base64 encoded "test_video_data"

echo "📋 Test Parameters:"
echo "   Claim ID: $CLAIM_ID"
echo "   Meeting ID: $MEETING_ID"
echo ""

echo "🚀 Testing video recording save with claim_id..."

# Test the video recording save endpoint
RESPONSE=$(curl -s -X POST "http://localhost:5000/api/webrtc/recordings/save" \
  -H "Content-Type: application/json" \
  -d "{
    \"meeting_id\": \"$MEETING_ID\",
    \"claim_id\": $CLAIM_ID,
    \"user_id\": \"doctor_001\",
    \"user_name\": \"Dr. Smith\",
    \"video_data\": \"$SAMPLE_VIDEO_DATA\",
    \"video_format\": \"webm\",
    \"duration_seconds\": 45.2,
    \"recording_type\": \"screen\"
  }")

echo "📤 Request sent to: http://localhost:5000/api/webrtc/recordings/save"
echo "📥 Response:"
echo "$RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$RESPONSE"

# If successful, extract recording ID and test viewing
if echo "$RESPONSE" | grep -q '"id"'; then
    echo ""
    echo "✅ Video recording save successful! Testing video viewing..."
    
    # Extract recording ID
    RECORDING_ID=$(echo "$RESPONSE" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    print(data['id'])
except:
    print('')
" 2>/dev/null)
    
    if [ ! -z "$RECORDING_ID" ]; then
        echo "🔍 Testing video view for recording ID: $RECORDING_ID"
        VIDEO_VIEW_RESPONSE=$(curl -s -I "http://localhost:5000/api/webrtc/recordings/$RECORDING_ID/view")
        echo "Video view response headers:"
        echo "$VIDEO_VIEW_RESPONSE"
    fi
fi

echo ""
echo "🔍 Testing claim recordings endpoint..."

# Test getting recordings by claim ID
echo "🎥 Testing get recordings by claim ID..."
RECORDINGS_RESPONSE=$(curl -s "http://localhost:5000/api/webrtc/claims/$CLAIM_ID/recordings")
echo "Response:"
echo "$RECORDINGS_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$RECORDINGS_RESPONSE"

echo ""
echo "📁 Testing get all media by claim ID..."

# Test getting all media by claim ID
MEDIA_RESPONSE=$(curl -s "http://localhost:5000/api/webrtc/claims/$CLAIM_ID/media")
echo "Response:"
echo "$MEDIA_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$MEDIA_RESPONSE"

echo ""
echo "✅ Video recording with claim_id testing completed!"
echo ""
echo "📋 Summary of available endpoints:"
echo "   POST /api/webrtc/recordings/save - Save video recording with claim_id"
echo "   GET  /api/webrtc/recordings/{id}/view - View video recording"
echo "   GET  /api/webrtc/claims/{claim_id}/recordings - Get all recordings for claim"
echo "   GET  /api/webrtc/claims/{claim_id}/media - Get all media for claim"
echo "   GET  /api/webrtc/claims/{claim_id}/images - Get all images for claim"
