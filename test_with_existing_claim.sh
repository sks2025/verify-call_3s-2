#!/bin/bash

echo "🧪 Testing API with existing claim ID..."
echo "======================================"

# First, let's try to get existing claims
echo "🔍 Checking for existing claims..."

# Try to get existing claims (this endpoint might not exist, but let's try)
EXISTING_CLAIMS=$(curl -s "http://localhost:5000/api/claims" 2>/dev/null)
echo "Existing claims response: $EXISTING_CLAIMS"

# Let's try with claim_id = 1 (which we know exists from the migration)
MEETING_ID="a104408c"
CLAIM_ID=1  # Use claim ID 1 which we know exists
SAMPLE_IMAGE="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="

echo ""
echo "📋 Test Parameters:"
echo "   Claim ID: $CLAIM_ID (using existing claim)"
echo "   Meeting ID: $MEETING_ID"
echo ""

echo "🚀 Testing dual image capture with existing claim_id..."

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

# If successful, extract image IDs and test viewing
if echo "$RESPONSE" | grep -q '"id"'; then
    echo ""
    echo "✅ Image capture successful! Testing image viewing..."
    
    # Extract doctor image ID
    DOCTOR_IMAGE_ID=$(echo "$RESPONSE" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    print(data['doctor_image']['id'])
except:
    print('')
" 2>/dev/null)
    
    if [ ! -z "$DOCTOR_IMAGE_ID" ]; then
        echo "🔍 Testing image view for doctor image ID: $DOCTOR_IMAGE_ID"
        IMAGE_VIEW_RESPONSE=$(curl -s -I "http://localhost:5000/api/webrtc/images/$DOCTOR_IMAGE_ID/view")
        echo "Image view response headers:"
        echo "$IMAGE_VIEW_RESPONSE"
    fi
fi

echo ""
echo "🔍 Testing claim media endpoints..."

# Test getting images by claim ID
echo "📸 Testing get images by claim ID..."
IMAGES_RESPONSE=$(curl -s "http://localhost:5000/api/webrtc/claims/$CLAIM_ID/images")
echo "Response:"
echo "$IMAGES_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$IMAGES_RESPONSE"

echo ""
echo "📁 Testing get all media by claim ID..."
MEDIA_RESPONSE=$(curl -s "http://localhost:5000/api/webrtc/claims/$CLAIM_ID/media")
echo "Response:"
echo "$MEDIA_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$IMAGES_RESPONSE"

echo ""
echo "✅ API testing completed!"
