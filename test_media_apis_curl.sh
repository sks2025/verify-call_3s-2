#!/bin/bash

echo "🧪 Testing Media APIs with cURL Commands"
echo "========================================"

# Configuration
BASE_URL="http://localhost:5000/api/webrtc"
CLAIM_ID=123456

echo "📋 Configuration:"
echo "   Base URL: $BASE_URL"
echo "   Claim ID: $CLAIM_ID"
echo ""

echo "🔍 1. GET ALL IMAGES FOR A CLAIM"
echo "curl -X GET \"$BASE_URL/claims/$CLAIM_ID/images\""
echo ""
curl -X GET "$BASE_URL/claims/$CLAIM_ID/images" \
  -H "Accept: application/json" \
  -w "\n\n📊 Response Status: %{http_code}\n📊 Response Time: %{time_total}s\n" \
  | python3 -m json.tool 2>/dev/null || echo "Response received"

echo ""
echo "🔍 2. GET ALL RECORDINGS FOR A CLAIM"
echo "curl -X GET \"$BASE_URL/claims/$CLAIM_ID/recordings\""
echo ""
curl -X GET "$BASE_URL/claims/$CLAIM_ID/recordings" \
  -H "Accept: application/json" \
  -w "\n\n📊 Response Status: %{http_code}\n📊 Response Time: %{time_total}s\n" \
  | python3 -m json.tool 2>/dev/null || echo "Response received"

echo ""
echo "🔍 3. GET COMPLETE MEDIA (IMAGES + RECORDINGS + LOCATION)"
echo "curl -X GET \"$BASE_URL/claims/$CLAIM_ID/media\""
echo ""
curl -X GET "$BASE_URL/claims/$CLAIM_ID/media" \
  -H "Accept: application/json" \
  -w "\n\n📊 Response Status: %{http_code}\n📊 Response Time: %{time_total}s\n" \
  | python3 -m json.tool 2>/dev/null || echo "Response received"

echo ""
echo "🔍 4. GET LOCATION DATA FOR A CLAIM"
echo "curl -X GET \"$BASE_URL/claims/$CLAIM_ID/locations\""
echo ""
curl -X GET "$BASE_URL/claims/$CLAIM_ID/locations" \
  -H "Accept: application/json" \
  -w "\n\n📊 Response Status: %{http_code}\n📊 Response Time: %{time_total}s\n" \
  | python3 -m json.tool 2>/dev/null || echo "Response received"

echo ""
echo "🔍 5. GET DOCTOR LOCATION ONLY"
echo "curl -X GET \"$BASE_URL/claims/$CLAIM_ID/locations/doctor\""
echo ""
curl -X GET "$BASE_URL/claims/$CLAIM_ID/locations/doctor" \
  -H "Accept: application/json" \
  -w "\n\n📊 Response Status: %{http_code}\n📊 Response Time: %{time_total}s\n" \
  | python3 -m json.tool 2>/dev/null || echo "Response received"

echo ""
echo "🔍 6. GET PATIENT LOCATION ONLY"
echo "curl -X GET \"$BASE_URL/claims/$CLAIM_ID/locations/patient\""
echo ""
curl -X GET "$BASE_URL/claims/$CLAIM_ID/locations/patient" \
  -H "Accept: application/json" \
  -w "\n\n📊 Response Status: %{http_code}\n📊 Response Time: %{time_total}s\n" \
  | python3 -m json.tool 2>/dev/null || echo "Response received"

echo ""
echo "🔍 7. TEST INDIVIDUAL IMAGE VIEW (Replace IMAGE_ID with actual ID)"
echo "curl -X GET \"$BASE_URL/images/IMAGE_ID/view\" -H \"Accept: image/*\""
echo ""
echo "📝 Example with image ID 52:"
curl -X GET "$BASE_URL/images/52/view" \
  -H "Accept: image/*" \
  -w "\n\n📊 Response Status: %{http_code}\n📊 Response Time: %{time_total}s\n" \
  -o /dev/null -s

echo ""
echo "🔍 8. TEST INDIVIDUAL IMAGE DOWNLOAD (Replace IMAGE_ID with actual ID)"
echo "curl -X GET \"$BASE_URL/images/IMAGE_ID/download\" -H \"Accept: image/*\""
echo ""
echo "📝 Example with image ID 52:"
curl -X GET "$BASE_URL/images/52/download" \
  -H "Accept: image/*" \
  -w "\n\n📊 Response Status: %{http_code}\n📊 Response Time: %{time_total}s\n" \
  -o /dev/null -s

echo ""
echo "🔍 9. TEST INDIVIDUAL RECORDING VIEW (Replace RECORDING_ID with actual ID)"
echo "curl -X GET \"$BASE_URL/recordings/RECORDING_ID/view\" -H \"Accept: video/*\""
echo ""
echo "📝 Example with recording ID 7:"
curl -X GET "$BASE_URL/recordings/7/view" \
  -H "Accept: video/*" \
  -w "\n\n📊 Response Status: %{http_code}\n📊 Response Time: %{time_total}s\n" \
  -o /dev/null -s

echo ""
echo "🔍 10. TEST INDIVIDUAL RECORDING DOWNLOAD (Replace RECORDING_ID with actual ID)"
echo "curl -X GET \"$BASE_URL/recordings/RECORDING_ID/download\" -H \"Accept: video/*\""
echo ""
echo "📝 Example with recording ID 7:"
curl -X GET "$BASE_URL/recordings/7/download" \
  -H "Accept: video/*" \
  -w "\n\n📊 Response Status: %{http_code}\n📊 Response Time: %{time_total}s\n" \
  -o /dev/null -s

echo ""
echo "🔍 11. SAVE NEW LOCATION DATA"
echo "curl -X POST \"$BASE_URL/locations/save\" -H \"Content-Type: application/json\" -d '{...}'"
echo ""
curl -X POST "$BASE_URL/locations/save" \
  -H "Content-Type: application/json" \
  -d '{
    "claim_id": 123456,
    "user_role": "doctor",
    "latitude": 37.7749,
    "longitude": -122.4194,
    "accuracy": 10.5,
    "address": "San Francisco, CA"
  }' \
  -w "\n\n📊 Response Status: %{http_code}\n📊 Response Time: %{time_total}s\n" \
  | python3 -m json.tool 2>/dev/null || echo "Response received"

echo ""
echo "🔍 12. CAPTURE DUAL IMAGES"
echo "curl -X POST \"$BASE_URL/images/capture-dual\" -H \"Content-Type: application/json\" -d '{...}'"
echo ""
curl -X POST "$BASE_URL/images/capture-dual" \
  -H "Content-Type: application/json" \
  -d '{
    "meeting_id": "test_meeting_123",
    "claim_id": 123456,
    "doctor_image_data": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",
    "patient_image_data": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",
    "doctor_user_id": "doctor_001",
    "doctor_user_name": "Dr. Smith",
    "patient_user_id": "patient_001",
    "patient_user_name": "Patient"
  }' \
  -w "\n\n📊 Response Status: %{http_code}\n📊 Response Time: %{time_total}s\n" \
  | python3 -m json.tool 2>/dev/null || echo "Response received"

echo ""
echo "🔍 13. SAVE VIDEO RECORDING"
echo "curl -X POST \"$BASE_URL/recordings/save\" -H \"Content-Type: application/json\" -d '{...}'"
echo ""
curl -X POST "$BASE_URL/recordings/save" \
  -H "Content-Type: application/json" \
  -d '{
    "meeting_id": "test_meeting_123",
    "claim_id": 123456,
    "user_id": "doctor_001",
    "user_name": "Dr. Smith",
    "video_data": "GkXfo59ChoEBQveBAULygQRC84EIQoKEd2VibUKHgQRChYECG",
    "video_format": "webm",
    "duration_seconds": 10.5,
    "recording_type": "screen"
  }' \
  -w "\n\n📊 Response Status: %{http_code}\n📊 Response Time: %{time_total}s\n" \
  | python3 -m json.tool 2>/dev/null || echo "Response received"

echo ""
echo "✅ All cURL API Tests Completed!"
echo ""
echo "📋 Summary of Available cURL Commands:"
echo ""
echo "🖼️  IMAGE APIs:"
echo "   # Get all images for a claim"
echo "   curl -X GET \"$BASE_URL/claims/$CLAIM_ID/images\""
echo ""
echo "   # View specific image"
echo "   curl -X GET \"$BASE_URL/images/{image_id}/view\""
echo ""
echo "   # Download specific image"
echo "   curl -X GET \"$BASE_URL/images/{image_id}/download\""
echo ""
echo "🎥 RECORDING APIs:"
echo "   # Get all recordings for a claim"
echo "   curl -X GET \"$BASE_URL/claims/$CLAIM_ID/recordings\""
echo ""
echo "   # View specific recording"
echo "   curl -X GET \"$BASE_URL/recordings/{recording_id}/view\""
echo ""
echo "   # Download specific recording"
echo "   curl -X GET \"$BASE_URL/recordings/{recording_id}/download\""
echo ""
echo "📍 LOCATION APIs:"
echo "   # Get all location data"
echo "   curl -X GET \"$BASE_URL/claims/$CLAIM_ID/locations\""
echo ""
echo "   # Get doctor location only"
echo "   curl -X GET \"$BASE_URL/claims/$CLAIM_ID/locations/doctor\""
echo ""
echo "   # Get patient location only"
echo "   curl -X GET \"$BASE_URL/claims/$CLAIM_ID/locations/patient\""
echo ""
echo "🎯 COMPLETE MEDIA API:"
echo "   # Get everything (images + recordings + location)"
echo "   curl -X GET \"$BASE_URL/claims/$CLAIM_ID/media\""
echo ""
echo "💾 SAVE APIs:"
echo "   # Save location data"
echo "   curl -X POST \"$BASE_URL/locations/save\" -H \"Content-Type: application/json\" -d '{...}'"
echo ""
echo "   # Capture dual images"
echo "   curl -X POST \"$BASE_URL/images/capture-dual\" -H \"Content-Type: application/json\" -d '{...}'"
echo ""
echo "   # Save video recording"
echo "   curl -X POST \"$BASE_URL/recordings/save\" -H \"Content-Type: application/json\" -d '{...}'"
echo ""
echo "🎉 All APIs are ready for use with cURL!"
