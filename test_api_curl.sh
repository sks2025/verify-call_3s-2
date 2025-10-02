#!/bin/bash

echo "🧪 Testing API with claim_id after migration..."
echo "=============================================="

# Test data
CLAIM_ID=123
MEETING_ID="test_migration_$(date +%s)"
SAMPLE_IMAGE="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="

echo "📋 Test Parameters:"
echo "   Claim ID: $CLAIM_ID"
echo "   Meeting ID: $MEETING_ID"
echo ""

echo "🚀 Testing dual image capture with claim_id..."

# Test the dual image capture endpoint
RESPONSE=$(curl -s -X POST "http://localhost:5000/api/webrtc/images/capture-dual" \
  -H "Content-Type: application/json" \
  -d "{
    \"meeting_id\": \"$MEETING_ID\",
    \"claim_id\": $CLAIM_ID,
    \"doctor_image_data\": \"$SAMPLE_IMAGE\",
    \"patient_image_data\": \"$SAMPLE_IMAGE\",
    \"image_format\": \"png\"
  }")

echo "📤 Request sent to: http://localhost:5000/api/webrtc/images/capture-dual"
echo "📥 Response:"
echo "$RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$RESPONSE"

echo ""
echo "🔍 Testing claim media endpoints..."

# Test getting images by claim ID
echo "📸 Testing get images by claim ID..."
IMAGES_RESPONSE=$(curl -s "http://localhost:5000/api/webrtc/claims/$CLAIM_ID/images")
echo "Response:"
echo "$IMAGES_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$IMAGES_RESPONSE"

echo ""
echo "🎥 Testing get recordings by claim ID..."
RECORDINGS_RESPONSE=$(curl -s "http://localhost:5000/api/webrtc/claims/$CLAIM_ID/recordings")
echo "Response:"
echo "$RECORDINGS_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$RECORDINGS_RESPONSE"

echo ""
echo "📁 Testing get all media by claim ID..."
MEDIA_RESPONSE=$(curl -s "http://localhost:5000/api/webrtc/claims/$CLAIM_ID/media")
echo "Response:"
echo "$MEDIA_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$MEDIA_RESPONSE"

echo ""
echo "✅ API testing completed!"
