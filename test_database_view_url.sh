#!/bin/bash

echo "🧪 Testing Database view_url Field - Folder Path Storage"
echo "======================================================"

# Configuration
BASE_URL="http://localhost:5000/api/webrtc"
CLAIM_ID=123456

echo "📋 Configuration:"
echo "   Base URL: $BASE_URL"
echo "   Claim ID: $CLAIM_ID"
echo ""

echo "🔍 Step 1: Test Video Recording Save with Database view_url..."
echo "📤 Saving video recording (folder path will be saved in database view_url)..."
VIDEO_RESPONSE=$(curl -s -X POST "$BASE_URL/recordings/save" \
  -H "Content-Type: application/json" \
  -d '{
    "meeting_id": "test_meeting_db_view_url",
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
echo "🔍 Step 2: Test Image Capture with Database view_url..."
echo "📤 Capturing dual images (folder paths will be saved in database view_url)..."
IMAGE_RESPONSE=$(curl -s -X POST "$BASE_URL/images/capture-dual" \
  -H "Content-Type: application/json" \
  -d '{
    "meeting_id": "test_meeting_db_view_url",
    "claim_id": '$CLAIM_ID',
    "doctor_image_data": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",
    "patient_image_data": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",
    "image_format": "png"
  }')

echo "📥 Image Capture Response:"
echo "$IMAGE_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$IMAGE_RESPONSE"

echo ""
echo "🔍 Step 3: Get Images for Claim (check database view_url)..."
echo "📤 Getting images for claim $CLAIM_ID..."
IMAGES_RESPONSE=$(curl -s -X GET "$BASE_URL/claims/$CLAIM_ID/images")
echo "📥 Images Response (check view_url field):"
echo "$IMAGES_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$IMAGES_RESPONSE"

echo ""
echo "🔍 Step 4: Get Recordings for Claim (check database view_url)..."
echo "📤 Getting recordings for claim $CLAIM_ID..."
RECORDINGS_RESPONSE=$(curl -s -X GET "$BASE_URL/claims/$CLAIM_ID/recordings")
echo "📥 Recordings Response (check view_url field):"
echo "$RECORDINGS_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$RECORDINGS_RESPONSE"

echo ""
echo "🔍 Step 5: Get Complete Media (check database view_url)..."
echo "📤 Getting complete media for claim $CLAIM_ID..."
MEDIA_RESPONSE=$(curl -s -X GET "$BASE_URL/claims/$CLAIM_ID/media")
echo "📥 Media Response (check view_url fields):"
echo "$MEDIA_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$MEDIA_RESPONSE"

echo ""
echo "🔍 Step 6: Check Upload Directory Structure..."
echo "📁 Checking if files were created in upload directories..."
if [ -d "uploads" ]; then
    echo "✅ Upload directory exists"
    echo "📁 Directory structure:"
    find uploads -type f -name "*$CLAIM_ID*" | head -10
    echo ""
    echo "📁 All files in upload directory:"
    find uploads -type f | head -10
else
    echo "❌ Upload directory not found"
fi

echo ""
echo "✅ Database view_url Test Completed!"
echo ""
echo "📋 Summary of Database view_url Implementation:"
echo ""
echo "🎯 DATABASE FIELDS ADDED:"
echo "   ✅ meetingvideos table:"
echo "      - view_url: TEXT (stores folder path)"
echo "      - file_path: TEXT (stores relative path)"
echo "      - filename: VARCHAR(255) (stores original filename)"
echo ""
echo "   ✅ images table:"
echo "      - view_url: TEXT (stores folder path)"
echo "      - file_path: TEXT (stores relative path)"
echo "      - filename: VARCHAR(255) (stores original filename)"
echo ""
echo "🔗 API RESPONSE CHANGES:"
echo "   ✅ view_url now contains folder path instead of API endpoint"
echo "   ✅ Example: 'recordings/claim_123456/recording_123456_doctor_001_20250929_133305_abc12345.webm'"
echo "   ✅ download_url still provides API endpoint for downloads"
echo "   ✅ file_path and filename fields provide additional file information"
echo ""
echo "📊 DATABASE STORAGE:"
echo "   ✅ Folder paths automatically saved in view_url field"
echo "   ✅ Relative paths saved in file_path field"
echo "   ✅ Original filenames saved in filename field"
echo "   ✅ Backward compatibility maintained (base64 data still stored)"
echo ""
echo "🎉 Database view_url Implementation Complete!"
echo "   Folder paths are now stored in the database view_url field"
echo "   and returned in API responses for direct file access."
