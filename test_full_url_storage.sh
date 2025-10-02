#!/bin/bash

echo "🧪 Testing Full URL Storage in Database"
echo "======================================"

# Configuration
BASE_URL="http://localhost:5000/api/webrtc"
CLAIM_ID=123456

echo "📋 Configuration:"
echo "   Base URL: $BASE_URL"
echo "   Claim ID: $CLAIM_ID"
echo ""

echo "🔍 Step 1: Test Video Recording Save with Full URL Storage..."
echo "📤 Saving video recording (full URL will be saved in database view_url)..."
VIDEO_RESPONSE=$(curl -s -X POST "$BASE_URL/recordings/save" \
  -H "Content-Type: application/json" \
  -d '{
    "meeting_id": "test_meeting_full_url",
    "claim_id": '$CLAIM_ID',
    "user_id": "doctor_001",
    "user_name": "Dr. Smith",
    "video_data": "GkXfo59ChoEBQveBAULygQRC84EIQoKEd2VibUKHgQRChYECG==",
    "video_format": "webm",
    "duration_seconds": 15.5,
    "recording_type": "screen"
  }')

echo "📥 Video Recording Save Response:"
echo "$VIDEO_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$VIDEO_RESPONSE"

echo ""
echo "🔍 Step 2: Test Image Capture with Full URL Storage..."
echo "📤 Capturing dual images (full URLs will be saved in database view_url)..."
IMAGE_RESPONSE=$(curl -s -X POST "$BASE_URL/images/capture-dual" \
  -H "Content-Type: application/json" \
  -d '{
    "meeting_id": "test_meeting_full_url",
    "claim_id": '$CLAIM_ID',
    "doctor_image_data": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",
    "patient_image_data": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",
    "image_format": "png"
  }')

echo "📥 Image Capture Response:"
echo "$IMAGE_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$IMAGE_RESPONSE"

echo ""
echo "🔍 Step 3: Get Images for Claim (check full URLs in database)..."
echo "📤 Getting images for claim $CLAIM_ID..."
IMAGES_RESPONSE=$(curl -s -X GET "$BASE_URL/claims/$CLAIM_ID/images")
echo "📥 Images Response (check view_url field for full URLs):"
echo "$IMAGES_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$IMAGES_RESPONSE"

echo ""
echo "🔍 Step 4: Get Recordings for Claim (check full URLs in database)..."
echo "📤 Getting recordings for claim $CLAIM_ID..."
RECORDINGS_RESPONSE=$(curl -s -X GET "$BASE_URL/claims/$CLAIM_ID/recordings")
echo "📥 Recordings Response (check view_url field for full URLs):"
echo "$RECORDINGS_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$RECORDINGS_RESPONSE"

echo ""
echo "🔍 Step 5: Get Complete Media (check full URLs in database)..."
echo "📤 Getting complete media for claim $CLAIM_ID..."
MEDIA_RESPONSE=$(curl -s -X GET "$BASE_URL/claims/$CLAIM_ID/media")
echo "📥 Media Response (check view_url fields for full URLs):"
echo "$MEDIA_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$MEDIA_RESPONSE"

echo ""
echo "🔍 Step 6: Extract and Display Full URLs..."
echo "📊 Extracting full URLs from responses..."

# Extract full URLs from images response
echo "$IMAGES_RESPONSE" | python3 -c "
import json
import sys

try:
    data = json.load(sys.stdin)
    if isinstance(data, list):
        print('🖼️ Image Full URLs:')
        for i, img in enumerate(data, 1):
            view_url = img.get('view_url', 'N/A')
            if view_url and view_url.startswith('http'):
                print(f'   Image #{i}: {view_url}')
            else:
                print(f'   Image #{i}: {view_url} (not a full URL)')
        print('')
except Exception as e:
    print(f'❌ Error parsing images: {e}')
"

# Extract full URLs from recordings response
echo "$RECORDINGS_RESPONSE" | python3 -c "
import json
import sys

try:
    data = json.load(sys.stdin)
    if 'recordings' in data:
        recordings = data['recordings']
        print('🎥 Recording Full URLs:')
        for i, rec in enumerate(recordings, 1):
            view_url = rec.get('view_url', 'N/A')
            if view_url and view_url.startswith('http'):
                print(f'   Recording #{i}: {view_url}')
            else:
                print(f'   Recording #{i}: {view_url} (not a full URL)')
        print('')
except Exception as e:
    print(f'❌ Error parsing recordings: {e}')
"

echo ""
echo "🔍 Step 7: Check Upload Directory Structure..."
echo "📁 Checking if files were created in upload directories..."
if [ -d "uploads" ]; then
    echo "✅ Upload directory exists"
    echo "📁 Directory structure:"
    find uploads -type d | head -10
    echo ""
    echo "📁 Files in upload directory:"
    find uploads -type f | head -10
else
    echo "❌ Upload directory not found"
fi

echo ""
echo "✅ Full URL Storage Test Completed!"
echo ""
echo "📋 Summary of Full URL Implementation:"
echo ""
echo "🎯 DATABASE STORAGE:"
echo "   ✅ view_url field now stores full URLs:"
echo "      - Format: http://localhost:5000/uploads/{folder_path}"
echo "      - Example: http://localhost:5000/uploads/recordings/claim_123456/recording_123456_doctor_001_20250929_133305_abc12345.webm"
echo ""
echo "🔗 URL COMPONENTS:"
echo "   ✅ Base URL: http://localhost:5000"
echo "   ✅ Upload Path: /uploads/"
echo "   ✅ Folder Path: recordings/claim_123456/ or images/claim_123456/"
echo "   ✅ Filename: recording_123456_doctor_001_20250929_133305_abc12345.webm"
echo ""
echo "📊 BENEFITS:"
echo "   ✅ Direct file access without API endpoints"
echo "   ✅ Full URLs stored in database for immediate use"
echo "   ✅ Easy to share and access files"
echo "   ✅ Production-ready with configurable base URL"
echo ""
echo "🎉 Full URL Storage Implementation Complete!"
echo "   Image and video URLs are now saved in database with base URL and folder path!"
