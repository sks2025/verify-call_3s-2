#!/bin/bash

echo "🧪 Testing File Access - Fixed Static File Serving"
echo "================================================="

# Configuration
BASE_URL="http://localhost:5000"

echo "📋 Configuration:"
echo "   Base URL: $BASE_URL"
echo ""

echo "🔍 Step 1: Check backend uploads directory..."
if [ -d "backend/uploads" ]; then
    echo "✅ Backend uploads directory exists"
    echo "📁 Files found:"
    find backend/uploads -name "*.webm" -o -name "*.png" | head -10
else
    echo "❌ Backend uploads directory not found"
fi

echo ""
echo "🔍 Step 2: Test specific video file access..."

# Test the specific video file we know exists
VIDEO_FILE="backend/uploads/recordings/claim_1234567/recording_1234567_user_g1vtb7kaoss_20250929_135102_e63b6709.webm"
if [ -f "$VIDEO_FILE" ]; then
    echo "🎥 Testing video file:"
    echo "   File: $VIDEO_FILE"
    relative_path=${VIDEO_FILE#backend/}
    full_url="$BASE_URL/$relative_path"
    echo "   URL: $full_url"
    
    # Test file access
    response=$(curl -s -I "$full_url" | head -1)
    echo "   Response: $response"
    
    if [[ $response == *"200 OK"* ]]; then
        echo "   ✅ File accessible!"
    else
        echo "   ❌ File not accessible - server needs restart"
    fi
else
    echo "⚠️ Video file not found: $VIDEO_FILE"
fi

echo ""
echo "🔍 Step 3: Test image file access..."

# Test an image file
IMAGE_FILE="backend/uploads/images/claim_123456/doctor_selfie_123456_doctor_001_20250929_135205_9ee9fa5c.png"
if [ -f "$IMAGE_FILE" ]; then
    echo "🖼️ Testing image file:"
    echo "   File: $IMAGE_FILE"
    relative_path=${IMAGE_FILE#backend/}
    full_url="$BASE_URL/$relative_path"
    echo "   URL: $full_url"
    
    # Test file access
    response=$(curl -s -I "$full_url" | head -1)
    echo "   Response: $response"
    
    if [[ $response == *"200 OK"* ]]; then
        echo "   ✅ File accessible!"
    else
        echo "   ❌ File not accessible - server needs restart"
    fi
else
    echo "⚠️ Image file not found: $IMAGE_FILE"
fi

echo ""
echo "🔍 Step 4: Test API endpoints for file URLs..."

# Get recordings for claim 1234567 (the one with the video file)
echo "📤 Getting recordings for claim 1234567..."
RECORDINGS_RESPONSE=$(curl -s -X GET "$BASE_URL/api/webrtc/claims/1234567/recordings")

echo "📥 Recordings Response:"
echo "$RECORDINGS_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$RECORDINGS_RESPONSE"

echo ""
echo "🔍 Step 5: Test direct file URLs..."

# Test direct file URLs
echo "🎥 Testing direct file URLs:"

# Video file
VIDEO_URL="http://localhost:5000/uploads/recordings/claim_1234567/recording_1234567_user_g1vtb7kaoss_20250929_135102_e63b6709.webm"
echo "   Video URL: $VIDEO_URL"
video_response=$(curl -s -I "$VIDEO_URL" | head -1)
echo "   Response: $video_response"

# Image file
IMAGE_URL="http://localhost:5000/uploads/images/claim_123456/doctor_selfie_123456_doctor_001_20250929_135205_9ee9fa5c.png"
echo "   Image URL: $IMAGE_URL"
image_response=$(curl -s -I "$IMAGE_URL" | head -1)
echo "   Response: $image_response"

echo ""
echo "🔍 Step 6: Check server status..."

# Check if server is running
server_status=$(curl -s -o /dev/null -w "%{http_code}" "$BASE_URL/docs")
if [ "$server_status" = "200" ]; then
    echo "✅ Server is running"
else
    echo "❌ Server is not responding"
fi

echo ""
echo "✅ File Access Test Completed!"
echo ""
echo "📋 Summary and Solutions:"
echo ""
echo "🎯 ISSUE: Files are saved but not accessible via URLs"
echo "   - Files exist in: backend/uploads/"
echo "   - URLs return: 404 Not Found"
echo ""
echo "🔧 SOLUTION: Restart FastAPI Server"
echo "   1. Stop the current server (Ctrl+C)"
echo "   2. Restart from backend directory:"
echo "      cd backend"
echo "      source venv/bin/activate"
echo "      python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 5000"
echo ""
echo "📁 After restart, these URLs should work:"
echo "   - Video: http://localhost:5000/uploads/recordings/claim_1234567/recording_1234567_user_g1vtb7kaoss_20250929_135102_e63b6709.webm"
echo "   - Image: http://localhost:5000/uploads/images/claim_123456/doctor_selfie_123456_doctor_001_20250929_135205_9ee9fa5c.png"
echo ""
echo "🎉 Once server is restarted, all uploaded files will be accessible!"
