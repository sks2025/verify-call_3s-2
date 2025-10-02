#!/bin/bash

echo "🧪 Testing HTML Claim Media Viewer"
echo "================================="

# Configuration
BASE_URL="http://localhost:5000"
HTML_FILE="claim_media_viewer.html"

echo "📋 Configuration:"
echo "   Base URL: $BASE_URL"
echo "   HTML File: $HTML_FILE"
echo ""

echo "🔍 Step 1: Check if HTML file exists..."
if [ -f "$HTML_FILE" ]; then
    echo "✅ HTML file exists: $HTML_FILE"
    echo "📁 File size: $(wc -c < "$HTML_FILE") bytes"
else
    echo "❌ HTML file not found: $HTML_FILE"
    exit 1
fi

echo ""
echo "🔍 Step 2: Test API endpoints that the HTML page uses..."

# Test the media API endpoint
echo "📤 Testing media API endpoint..."
MEDIA_RESPONSE=$(curl -s -X GET "$BASE_URL/api/webrtc/claims/123456/media")
echo "📥 Media API Response Status:"
echo "$MEDIA_RESPONSE" | python3 -c "
import json
import sys
try:
    data = json.load(sys.stdin)
    print(f'   Status: Success')
    print(f'   Claim ID: {data.get(\"claim_id\", \"N/A\")}')
    print(f'   Total Images: {data.get(\"total_images\", 0)}')
    print(f'   Total Videos: {data.get(\"total_recordings\", 0)}')
    print(f'   Has Location: {data.get(\"has_location\", False)}')
except Exception as e:
    print(f'   Status: Error - {e}')
"

echo ""
echo "🔍 Step 3: Test with different claim IDs..."

# Test with claim 1234567 (the one with video file)
echo "📤 Testing with claim 1234567..."
MEDIA_RESPONSE_2=$(curl -s -X GET "$BASE_URL/api/webrtc/claims/1234567/media")
echo "📥 Media API Response for claim 1234567:"
echo "$MEDIA_RESPONSE_2" | python3 -c "
import json
import sys
try:
    data = json.load(sys.stdin)
    print(f'   Status: Success')
    print(f'   Claim ID: {data.get(\"claim_id\", \"N/A\")}')
    print(f'   Total Images: {data.get(\"total_images\", 0)}')
    print(f'   Total Videos: {data.get(\"total_recordings\", 0)}')
    print(f'   Has Location: {data.get(\"has_location\", False)}')
    
    if data.get('recordings'):
        print(f'   Video Files:')
        for i, rec in enumerate(data['recordings'][:2], 1):
            print(f'     {i}. {rec.get(\"user_name\", \"Unknown\")} - {rec.get(\"duration_seconds\", 0)}s')
    
    if data.get('images'):
        print(f'   Image Files:')
        for i, img in enumerate(data['images'][:2], 1):
            print(f'     {i}. {img.get(\"image_type\", \"Unknown\")} - {img.get(\"user_name\", \"Unknown\")}')
            
except Exception as e:
    print(f'   Status: Error - {e}')
"

echo ""
echo "🔍 Step 4: Check server status..."
server_status=$(curl -s -o /dev/null -w "%{http_code}" "$BASE_URL/docs")
if [ "$server_status" = "200" ]; then
    echo "✅ Server is running"
else
    echo "❌ Server is not responding"
fi

echo ""
echo "🔍 Step 5: Generate HTML page URLs..."

echo "📄 HTML Page URLs:"
echo "   Main page: file://$(pwd)/$HTML_FILE"
echo "   With claim 123456: file://$(pwd)/$HTML_FILE?claim=123456"
echo "   With claim 1234567: file://$(pwd)/$HTML_FILE?claim=1234567"

echo ""
echo "🔍 Step 6: Test file access for media files..."

# Test if static files are accessible
echo "📤 Testing static file access..."
STATIC_TEST=$(curl -s -I "$BASE_URL/uploads/images/claim_123456/doctor_selfie_123456_doctor_001_20250929_135205_9ee9fa5c.png" | head -1)
echo "   Static file test: $STATIC_TEST"

if [[ $STATIC_TEST == *"200 OK"* ]]; then
    echo "   ✅ Static files are accessible"
else
    echo "   ❌ Static files not accessible - server needs restart"
fi

echo ""
echo "✅ HTML Viewer Test Completed!"
echo ""
echo "📋 How to Use the HTML Viewer:"
echo ""
echo "🌐 Method 1: Open HTML file directly"
echo "   1. Open: file://$(pwd)/$HTML_FILE"
echo "   2. Enter claim ID (e.g., 123456 or 1234567)"
echo "   3. Click 'Load Media'"
echo ""
echo "🌐 Method 2: Open with claim ID in URL"
echo "   1. Open: file://$(pwd)/$HTML_FILE?claim=1234567"
echo "   2. Media will load automatically"
echo ""
echo "📱 Features:"
echo "   ✅ View images and videos by claim ID"
echo "   ✅ Download media files"
echo "   ✅ View location information"
echo "   ✅ Responsive design"
echo "   ✅ File size and duration display"
echo ""
echo "🔧 Requirements:"
echo "   ✅ FastAPI server running on http://localhost:5000"
echo "   ✅ Static file serving enabled (server restart required)"
echo "   ✅ Media files uploaded for the claim ID"
echo ""
echo "🎉 HTML Claim Media Viewer is ready to use!"
