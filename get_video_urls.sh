#!/bin/bash

echo "🎥 Getting Video URLs for Your Recordings"
echo "========================================"

# Configuration
BASE_URL="http://localhost:5000/api/webrtc"
CLAIM_ID=123456

echo "📋 Configuration:"
echo "   Base URL: $BASE_URL"
echo "   Claim ID: $CLAIM_ID"
echo ""

echo "🔍 Getting all recordings for claim $CLAIM_ID..."
RECORDINGS_RESPONSE=$(curl -s -X GET "$BASE_URL/claims/$CLAIM_ID/recordings")

echo "📥 Recordings Response:"
echo "$RECORDINGS_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$RECORDINGS_RESPONSE"

echo ""
echo "🔗 Extracting Video URLs..."

# Extract recording IDs and create URLs
echo "$RECORDINGS_RESPONSE" | python3 -c "
import json
import sys

try:
    data = json.load(sys.stdin)
    if 'recordings' in data:
        recordings = data['recordings']
        print(f'📊 Found {len(recordings)} recordings:')
        print('')
        
        for i, rec in enumerate(recordings, 1):
            rec_id = rec.get('id', 'N/A')
            user_name = rec.get('user_name', 'Unknown')
            created_at = rec.get('created_at', 'N/A')
            file_size = rec.get('file_size_bytes', 0)
            
            print(f'🎥 Recording #{i}:')
            print(f'   ID: {rec_id}')
            print(f'   User: {user_name}')
            print(f'   Created: {created_at}')
            print(f'   Size: {file_size:,} bytes')
            print(f'   View URL: http://localhost:5000/api/webrtc/recordings/{rec_id}/view')
            print(f'   Download URL: http://localhost:5000/api/webrtc/recordings/{rec_id}/download')
            print('')
            
    elif 'video_recordings' in data:
        recordings = data['video_recordings']
        print(f'📊 Found {len(recordings)} video recordings:')
        print('')
        
        for i, rec in enumerate(recordings, 1):
            rec_id = rec.get('id', 'N/A')
            user_name = rec.get('user_name', 'Unknown')
            created_at = rec.get('created_at', 'N/A')
            file_size = rec.get('file_size_bytes', 0)
            
            print(f'🎥 Video Recording #{i}:')
            print(f'   ID: {rec_id}')
            print(f'   User: {user_name}')
            print(f'   Created: {created_at}')
            print(f'   Size: {file_size:,} bytes')
            print(f'   View URL: http://localhost:5000/api/webrtc/recordings/{rec_id}/view')
            print(f'   Download URL: http://localhost:5000/api/webrtc/recordings/{rec_id}/download')
            print('')
    else:
        print('❌ No recordings found in response')
        
except Exception as e:
    print(f'❌ Error parsing response: {e}')
"

echo ""
echo "🔍 Testing Video Access..."

# Test the most recent recording
LATEST_RECORDING_ID=$(echo "$RECORDINGS_RESPONSE" | python3 -c "
import json
import sys
try:
    data = json.load(sys.stdin)
    if 'recordings' in data and data['recordings']:
        print(data['recordings'][0]['id'])
    elif 'video_recordings' in data and data['video_recordings']:
        print(data['video_recordings'][0]['id'])
    else:
        print('none')
except:
    print('none')
")

if [ "$LATEST_RECORDING_ID" != "none" ] && [ "$LATEST_RECORDING_ID" != "" ]; then
    echo "🧪 Testing access to recording ID: $LATEST_RECORDING_ID"
    
    echo "📤 Testing view URL..."
    VIEW_TEST=$(curl -s -I "http://localhost:5000/api/webrtc/recordings/$LATEST_RECORDING_ID/view" | head -1)
    echo "   View URL Response: $VIEW_TEST"
    
    echo "📤 Testing download URL..."
    DOWNLOAD_TEST=$(curl -s -I "http://localhost:5000/api/webrtc/recordings/$LATEST_RECORDING_ID/download" | head -1)
    echo "   Download URL Response: $DOWNLOAD_TEST"
    
    echo ""
    echo "🔗 Direct Video URLs for Recording ID $LATEST_RECORDING_ID:"
    echo "   View: http://localhost:5000/api/webrtc/recordings/$LATEST_RECORDING_ID/view"
    echo "   Download: http://localhost:5000/api/webrtc/recordings/$LATEST_RECORDING_ID/download"
else
    echo "⚠️ No recordings found to test"
fi

echo ""
echo "📁 Checking Upload Directory for Direct File Access..."
if [ -d "uploads" ]; then
    echo "✅ Upload directory exists"
    echo "📁 Video files found:"
    find uploads -name "*.webm" -type f | head -5
    echo ""
    echo "🔗 Direct File URLs (if static serving is configured):"
    find uploads -name "*.webm" -type f | head -3 | while read file; do
        relative_path=${file#uploads/}
        echo "   http://localhost:5000/uploads/$relative_path"
    done
else
    echo "❌ Upload directory not found"
fi

echo ""
echo "✅ Video URL Extraction Complete!"
echo ""
echo "📋 Summary:"
echo "   🎥 Multiple ways to access videos:"
echo "     1. API View URL: http://localhost:5000/api/webrtc/recordings/{id}/view"
echo "     2. API Download URL: http://localhost:5000/api/webrtc/recordings/{id}/download"
echo "     3. Direct File URL: http://localhost:5000/uploads/{file_path}"
echo ""
echo "   🔧 For production, replace 'localhost:5000' with your domain"
echo "   📱 Use view URLs for streaming, download URLs for file downloads"
