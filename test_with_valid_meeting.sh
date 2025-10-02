#!/bin/bash

echo "🧪 Testing API with valid meeting ID..."
echo "======================================"

# First, let's create a test meeting or use an existing one
echo "🔍 Checking for existing meetings..."

# Try to get existing meetings
EXISTING_MEETINGS=$(curl -s "http://localhost:5000/api/webrtc/meetings" 2>/dev/null)
echo "Existing meetings response: $EXISTING_MEETINGS"

# Use a simple meeting ID that might exist
MEETING_ID="a104408c"  # This was in your original request
CLAIM_ID=123
SAMPLE_IMAGE="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="

echo ""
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

# If successful, extract image IDs and test viewing
if echo "$RESPONSE" | grep -q '"id"'; then
    echo ""
    echo "✅ Image capture successful! Testing image viewing..."
    
    # Extract doctor image ID (this is a simple extraction, might need adjustment)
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
echo "$MEDIA_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$MEDIA_RESPONSE"

echo ""
echo "✅ API testing completed!"
