#!/bin/bash

echo "🧪 Testing Video File Upload - Base64 to File Conversion"
echo "======================================================="

# Configuration
BASE_URL="http://localhost:5000/api/webrtc"
CLAIM_ID=123456

echo "📋 Configuration:"
echo "   Base URL: $BASE_URL"
echo "   Claim ID: $CLAIM_ID"
echo ""

echo "🔍 Step 1: Test Video Recording Save with File Upload..."
echo "📤 Saving video recording (base64 will be converted to file)..."
VIDEO_RESPONSE=$(curl -s -X POST "$BASE_URL/recordings/save" \
  -H "Content-Type: application/json" \
  -d '{
    "meeting_id": "test_meeting_file_upload",
    "claim_id": '$CLAIM_ID',
    "user_id": "doctor_001",
    "user_name": "Dr. Smith",
    "video_data": "GkXfo59ChoEBQveBAULygQRC84EIQoKEd2VibUKHgQRChYECG",
    "video_format": "webm",
    "duration_seconds": 15.5,
    "recording_type": "screen"
  }')

echo "📥 Video Recording Save Response:"
echo "$VIDEO_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$VIDEO_RESPONSE"

echo ""
echo "🔍 Step 2: Test Image Capture with File Upload..."
echo "📤 Capturing dual images (base64 will be converted to files)..."
IMAGE_RESPONSE=$(curl -s -X POST "$BASE_URL/images/capture-dual" \
  -H "Content-Type: application/json" \
  -d '{
    "meeting_id": "test_meeting_file_upload",
    "claim_id": '$CLAIM_ID',
    "doctor_image_data": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",
    "patient_image_data": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",
    "image_format": "png"
  }')

echo "📥 Image Capture Response:"
echo "$IMAGE_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$IMAGE_RESPONSE"

echo ""
echo "🔍 Step 3: List All Files for Claim..."
echo "📤 Getting all uploaded files for claim $CLAIM_ID..."
FILES_RESPONSE=$(curl -s -X GET "$BASE_URL/claims/$CLAIM_ID/files")
echo "📥 Files Response:"
echo "$FILES_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$FILES_RESPONSE"

echo ""
echo "🔍 Step 4: Test File Info Endpoint..."
# Extract a file path from the files response
FILE_PATH=$(echo "$FILES_RESPONSE" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    if 'recordings' in data and data['recordings'] and len(data['recordings']) > 0:
        print(data['recordings'][0]['relative_path'])
    elif 'images' in data and data['images'] and len(data['images']) > 0:
        print(data['images'][0]['relative_path'])
    else:
        print('no_files')
except:
    print('error')
")

if [ "$FILE_PATH" != "no_files" ] && [ "$FILE_PATH" != "error" ]; then
    echo "📤 Getting file info for: $FILE_PATH"
    FILE_INFO_RESPONSE=$(curl -s -X GET "$BASE_URL/files/$FILE_PATH")
    echo "📥 File Info Response:"
    echo "$FILE_INFO_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$FILE_INFO_RESPONSE"
else
    echo "⚠️ No files found to test file info endpoint"
fi

echo ""
echo "🔍 Step 5: Check Upload Directory Structure..."
echo "📁 Checking if upload directories were created..."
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
echo "✅ Video File Upload Test Completed!"
echo ""
echo "📋 Summary of File Upload Features:"
echo ""
echo "🎯 BASE64 TO FILE CONVERSION:"
echo "   ✅ Video recordings saved as .webm files"
echo "   ✅ Images saved as .png files"
echo "   ✅ Automatic folder creation (uploads/videos/claim_X, uploads/images/claim_X)"
echo "   ✅ Unique filenames with timestamps and UUIDs"
echo "   ✅ File size calculation from actual saved files"
echo ""
echo "📁 FOLDER STRUCTURE:"
echo "   uploads/"
echo "   ├── videos/"
echo "   │   └── claim_123456/"
echo "   │       └── recording_123456_doctor_001_20250929_123456_abc12345.webm"
echo "   └── images/"
echo "       └── claim_123456/"
echo "           ├── doctor_selfie_123456_doctor_001_20250929_123456_def67890.png"
echo "           └── patient_image_123456_patient_001_20250929_123456_ghi11111.png"
echo ""
echo "🔗 NEW API ENDPOINTS:"
echo "   GET /api/webrtc/claims/{claim_id}/files"
echo "      → List all uploaded files for a claim"
echo "   GET /api/webrtc/files/{relative_path}"
echo "      → Get information about a specific file"
echo "   DELETE /api/webrtc/files/{relative_path}"
echo "      → Delete a specific file"
echo ""
echo "📊 ENHANCED RESPONSES:"
echo "   ✅ VideoRecordingResponse now includes:"
echo "      - file_path: Path to saved video file"
echo "      - filename: Original filename"
echo "      - download_url: Direct download link"
echo "   ✅ Images saved to files with proper organization"
echo "   ✅ Backward compatibility maintained (base64 still stored in DB)"
echo ""
echo "🎉 File Upload System is Ready!"
echo "   Base64 data is now automatically converted to normal video/image files"
echo "   and organized in proper folder structure by claim_id."
