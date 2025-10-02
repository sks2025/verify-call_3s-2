#!/bin/bash

echo "🧪 Testing Static File Access - Video and Image URLs"
echo "=================================================="

# Configuration
BASE_URL="http://localhost:5000"
CLAIM_ID=123456

echo "📋 Configuration:"
echo "   Base URL: $BASE_URL"
echo "   Claim ID: $CLAIM_ID"
echo ""

echo "🔍 Step 1: Check if uploads directory exists..."
if [ -d "uploads" ]; then
    echo "✅ Uploads directory exists"
    echo "📁 Directory structure:"
    find uploads -type d | head -10
    echo ""
    echo "📁 Files in upload directory:"
    find uploads -type f | head -10
else
    echo "❌ Uploads directory not found"
    echo "📁 Creating uploads directory structure..."
    mkdir -p uploads/recordings/claim_123456
    mkdir -p uploads/images/claim_123456
    echo "✅ Uploads directory created"
fi

echo ""
echo "🔍 Step 2: Test static file access for existing files..."

# Find existing video files
VIDEO_FILES=$(find uploads -name "*.webm" -type f | head -3)
if [ -n "$VIDEO_FILES" ]; then
    echo "🎥 Testing video file access:"
    echo "$VIDEO_FILES" | while read video_file; do
        relative_path=${video_file#uploads/}
        full_url="$BASE_URL/uploads/$relative_path"
        echo "   File: $video_file"
        echo "   URL: $full_url"
        
        # Test file access
        response=$(curl -s -I "$full_url" | head -1)
        echo "   Response: $response"
        echo ""
    done
else
    echo "⚠️ No video files found in uploads directory"
fi

# Find existing image files
IMAGE_FILES=$(find uploads -name "*.png" -type f | head -3)
if [ -n "$IMAGE_FILES" ]; then
    echo "🖼️ Testing image file access:"
    echo "$IMAGE_FILES" | while read image_file; do
        relative_path=${image_file#uploads/}
        full_url="$BASE_URL/uploads/$relative_path"
        echo "   File: $image_file"
        echo "   URL: $full_url"
        
        # Test file access
        response=$(curl -s -I "$full_url" | head -1)
        echo "   Response: $response"
        echo ""
    done
else
    echo "⚠️ No image files found in uploads directory"
fi

echo ""
echo "🔍 Step 3: Test API endpoints for file URLs..."

# Get recordings for claim
echo "📤 Getting recordings for claim $CLAIM_ID..."
RECORDINGS_RESPONSE=$(curl -s -X GET "$BASE_URL/api/webrtc/claims/$CLAIM_ID/recordings")

# Extract and test URLs from recordings
echo "$RECORDINGS_RESPONSE" | python3 -c "
import json
import sys
import subprocess

try:
    data = json.load(sys.stdin)
    if 'recordings' in data and data['recordings']:
        print('🎥 Testing recording URLs:')
        for i, rec in enumerate(data['recordings'][:3], 1):  # Test first 3
            rec_id = rec.get('id', 'N/A')
            view_url = rec.get('view_url', '')
            download_url = rec.get('download_url', '')
            
            print(f'   Recording #{i} (ID: {rec_id}):')
            print(f'     View URL: {view_url}')
            print(f'     Download URL: {download_url}')
            
            # Test view URL
            if view_url.startswith('http'):
                try:
                    result = subprocess.run(['curl', '-s', '-I', view_url], capture_output=True, text=True)
                    response = result.stdout.split('\n')[0] if result.stdout else 'No response'
                    print(f'     View Response: {response}')
                except:
                    print(f'     View Response: Error testing URL')
            
            print('')
    else:
        print('⚠️ No recordings found in response')
        
except Exception as e:
    print(f'❌ Error parsing recordings: {e}')
"

echo ""
echo "🔍 Step 4: Test direct file access with known files..."

# Test with the specific file we know exists
KNOWN_FILE="uploads/recordings/claim_1234567/recording_1234567_user_g1vtb7kaoss_20250929_135102_e63b6709.webm"
if [ -f "$KNOWN_FILE" ]; then
    echo "🎥 Testing known file access:"
    echo "   File: $KNOWN_FILE"
    relative_path=${KNOWN_FILE#uploads/}
    full_url="$BASE_URL/uploads/$relative_path"
    echo "   URL: $full_url"
    
    # Test file access
    response=$(curl -s -I "$full_url" | head -1)
    echo "   Response: $response"
    
    # Test file download
    echo "   Testing file download..."
    download_response=$(curl -s -o /dev/null -w "%{http_code}" "$full_url")
    echo "   Download Response Code: $download_response"
else
    echo "⚠️ Known test file not found: $KNOWN_FILE"
fi

echo ""
echo "🔍 Step 5: Create test file and verify access..."

# Create a test file
TEST_DIR="uploads/test"
TEST_FILE="$TEST_DIR/test.txt"
mkdir -p "$TEST_DIR"
echo "This is a test file for static file serving" > "$TEST_FILE"

if [ -f "$TEST_FILE" ]; then
    echo "📝 Testing with created test file:"
    echo "   File: $TEST_FILE"
    relative_path=${TEST_FILE#uploads/}
    full_url="$BASE_URL/uploads/$relative_path"
    echo "   URL: $full_url"
    
    # Test file access
    response=$(curl -s -I "$full_url" | head -1)
    echo "   Response: $response"
    
    # Test file content
    content=$(curl -s "$full_url")
    echo "   Content: $content"
    
    # Clean up test file
    rm -rf "$TEST_DIR"
    echo "   ✅ Test file cleaned up"
fi

echo ""
echo "✅ Static File Access Test Completed!"
echo ""
echo "📋 Summary:"
echo "   🎯 Static file serving should be configured at:"
echo "      - URL: http://localhost:5000/uploads/"
echo "      - Directory: uploads/"
echo ""
echo "   🔧 If files are not accessible:"
echo "      1. Restart the FastAPI server"
echo "      2. Check that uploads directory exists"
echo "      3. Verify file permissions"
echo "      4. Check server logs for mounting messages"
echo ""
echo "   📁 File access examples:"
echo "      - Video: http://localhost:5000/uploads/recordings/claim_123456/recording_123456_doctor_001_20250929_133305_abc12345.webm"
echo "      - Image: http://localhost:5000/uploads/images/claim_123456/doctor_selfie_123456_doctor_001_20250929_133305_b988295b.png"
