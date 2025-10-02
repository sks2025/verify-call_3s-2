#!/bin/bash

CLAIM_ID=6
CLAIM_NUMBER="123456654321"
MEETING_ID="test-meeting-$CLAIM_ID"

echo "=========================================="
echo "Uploading Test Media for Claim: $CLAIM_NUMBER"
echo "=========================================="
echo ""

# Step 1: Create Meeting First
echo "1. Creating meeting..."
MEETING_RESPONSE=$(curl -s -X POST "http://localhost:5000/api/webrtc/meetings/create" \
  -H "Content-Type: application/json" \
  -d '{
    "meeting_name": "Test Meeting for Claim '$CLAIM_NUMBER'",
    "user_name": "Dr. Test",
    "user_email": "test@example.com",
    "is_private": false
  }')

echo "$MEETING_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$MEETING_RESPONSE"

# Extract actual meeting_id from response
ACTUAL_MEETING_ID=$(echo "$MEETING_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['meeting_id'])" 2>/dev/null)

if [ -z "$ACTUAL_MEETING_ID" ]; then
    echo "❌ Failed to create meeting"
    exit 1
fi

echo ""
echo "✅ Meeting created: $ACTUAL_MEETING_ID"
echo ""

# Create test image base64
TEST_IMAGE_BASE64="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="

# Create test video base64
TEST_VIDEO_BASE64="AAAAIGZ0eXBpc29tAAACAGlzb21pc28yYXZjMW1wNDEAAAAIZnJlZQAACKBtZGF0AAACrgYF//+q3EXpvebZSLeWLNgg2SPu73gyNjQgLSBjb3JlIDE0OCByMjY0MyA1YzY1NzA0IC0gSC4yNjQvTVBFRy00IEFWQyBjb2RlYyAtIENvcHlsZWZ0IDIwMDMtMjAxNSAtIGh0dHA6Ly93d3cudmlkZW9sYW4ub3JnL3gyNjQuaHRtbCAtIG9wdGlvbnM6IGNhYmFjPTEgcmVmPTMgZGVibG9jaz0xOjA6MCBhbmFseXNlPTB4MzoweDExMyBtZT1oZXggc3VibWU9NyBwc3k9MSBwc3lfcmQ9MS4wMDowLjAwIG1peGVkX3JlZj0xIG1lX3JhbmdlPTE2IGNocm9tYV9tZT0xIHRyZWxsaXM9MSA4eDhkY3Q9MSBjcW09MCBkZWFkem9uZT0yMSwxMSBmYXN0X3Bza2lwPTEgY2hyb21hX3FwX29mZnNldD0tMiB0aHJlYWRzPTYgbG9va2FoZWFkX3RocmVhZHM9MSBzbGljZWRfdGhyZWFkcz0wIG5yPTAgZGVjaW1hdGU9MSBpbnRlcmxhY2VkPTAgYmx1cmF5X2NvbXBhdD0wIGNvbnN0cmFpbmVkX2ludHJhPTAgYmZyYW1lcz0zIGJfcHlyYW1pZD0yIGJfYWRhcHQ9MSBiX2JpYXM9MCBkaXJlY3Q9MSB3ZWlnaHRiPTEgb3Blbl9nb3A9MCB3ZWlnaHRwPTIga2V5aW50PTI1MCBrZXlpbnRfbWluPTI1IHNjZW5lY3V0PTQwIGludHJhX3JlZnJlc2g9MCByY19sb29rYWhlYWQ9NDAgcmM9Y3JmIG1idHJlZT0xIGNyZj0yMy4wIHFjb21wPTAuNjAgcXBtaW49MCBxcG1heD02OSBxcHN0ZXA9NCBpcF9yYXRpbz0xLjQwIGFxPTE6MS4wMAA="

echo "2. Uploading test images..."
IMAGE_RESPONSE=$(curl -s -X POST "http://localhost:5000/api/webrtc/images/capture-dual" \
  -H "Content-Type: application/json" \
  -d '{
    "meeting_id": "'$ACTUAL_MEETING_ID'",
    "claim_id": '$CLAIM_ID',
    "doctor_image_data": "data:image/png;base64,'$TEST_IMAGE_BASE64'",
    "patient_image_data": "data:image/png;base64,'$TEST_IMAGE_BASE64'",
    "image_format": "png"
  }')

echo "$IMAGE_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$IMAGE_RESPONSE"
echo ""

echo "3. Uploading test video recording..."
VIDEO_RESPONSE=$(curl -s -X POST "http://localhost:5000/api/webrtc/recordings/save" \
  -H "Content-Type: application/json" \
  -d '{
    "meeting_id": "'$ACTUAL_MEETING_ID'",
    "claim_id": '$CLAIM_ID',
    "user_id": "doctor_001",
    "user_name": "Dr. Test",
    "video_data": "data:video/webm;base64,'$TEST_VIDEO_BASE64'",
    "video_format": "webm",
    "duration_seconds": 10,
    "recording_type": "screen"
  }')

echo "$VIDEO_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$VIDEO_RESPONSE"
echo ""

echo "=========================================="
echo "Verification"
echo "=========================================="
echo ""

# Check if data was uploaded
MEDIA_RESPONSE=$(curl -s "http://localhost:5000/api/webrtc/claims/$CLAIM_ID/media")
IMAGES_COUNT=$(echo "$MEDIA_RESPONSE" | python3 -c "import sys, json; print(len(json.load(sys.stdin).get('images', [])))" 2>/dev/null || echo "0")
RECORDINGS_COUNT=$(echo "$MEDIA_RESPONSE" | python3 -c "import sys, json; print(len(json.load(sys.stdin).get('recordings', [])))" 2>/dev/null || echo "0")

echo "After upload:"
echo "  Images: $IMAGES_COUNT"
echo "  Recordings: $RECORDINGS_COUNT"
echo ""

if [ "$IMAGES_COUNT" -gt "0" ] || [ "$RECORDINGS_COUNT" -gt "0" ]; then
    echo "✅ Test data uploaded successfully!"
    echo ""
    echo "Now generate PDF:"
    echo "  curl -X GET \"http://localhost:5000/api/pdf/claim/$CLAIM_NUMBER/report\" --output test_report.pdf"
    echo ""
    echo "Or use:"
    echo "  curl -X GET \"http://localhost:5000/api/claims/$CLAIM_NUMBER/pdf\" --output test_report.pdf"
else
    echo "❌ Upload failed. Check above responses for errors."
fi
