#!/bin/bash

echo "🧪 Testing Location Functionality with Claim ID..."
echo "================================================"

# Test data
CLAIM_ID=123456
DOCTOR_LAT=37.7749
DOCTOR_LNG=-122.4194
PATIENT_LAT=37.7849
PATIENT_LNG=-122.4094

echo "📋 Test Parameters:"
echo "   Claim ID: $CLAIM_ID"
echo "   Doctor Location: $DOCTOR_LAT, $DOCTOR_LNG"
echo "   Patient Location: $PATIENT_LAT, $PATIENT_LNG"
echo ""

echo "🚀 Testing doctor location save..."

# Test saving doctor location
DOCTOR_RESPONSE=$(curl -s -X POST "http://localhost:5000/api/webrtc/locations/save" \
  -H "Content-Type: application/json" \
  -d "{
    \"claim_id\": $CLAIM_ID,
    \"user_role\": \"doctor\",
    \"latitude\": $DOCTOR_LAT,
    \"longitude\": $DOCTOR_LNG,
    \"accuracy\": 10.5,
    \"address\": \"San Francisco, CA\"
  }")

echo "📤 Doctor location save response:"
echo "$DOCTOR_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$DOCTOR_RESPONSE"

echo ""
echo "🚀 Testing patient location save..."

# Test saving patient location
PATIENT_RESPONSE=$(curl -s -X POST "http://localhost:5000/api/webrtc/locations/save" \
  -H "Content-Type: application/json" \
  -d "{
    \"claim_id\": $CLAIM_ID,
    \"user_role\": \"patient\",
    \"latitude\": $PATIENT_LAT,
    \"longitude\": $PATIENT_LNG,
    \"accuracy\": 15.0,
    \"address\": \"San Francisco, CA\"
  }")

echo "📤 Patient location save response:"
echo "$PATIENT_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$PATIENT_RESPONSE"

echo ""
echo "🔍 Testing get all locations for claim..."

# Test getting all locations for claim
ALL_LOCATIONS=$(curl -s "http://localhost:5000/api/webrtc/claims/$CLAIM_ID/locations")
echo "📥 All locations response:"
echo "$ALL_LOCATIONS" | python3 -m json.tool 2>/dev/null || echo "$ALL_LOCATIONS"

echo ""
echo "🔍 Testing get doctor location for claim..."

# Test getting doctor location
DOCTOR_LOCATION=$(curl -s "http://localhost:5000/api/webrtc/claims/$CLAIM_ID/locations/doctor")
echo "📥 Doctor location response:"
echo "$DOCTOR_LOCATION" | python3 -m json.tool 2>/dev/null || echo "$DOCTOR_LOCATION"

echo ""
echo "🔍 Testing get patient location for claim..."

# Test getting patient location
PATIENT_LOCATION=$(curl -s "http://localhost:5000/api/webrtc/claims/$CLAIM_ID/locations/patient")
echo "📥 Patient location response:"
echo "$PATIENT_LOCATION" | python3 -m json.tool 2>/dev/null || echo "$PATIENT_LOCATION"

echo ""
echo "✅ Location functionality testing completed!"
echo ""
echo "📋 Summary of available endpoints:"
echo "   POST /api/webrtc/locations/save - Save doctor/patient location with claim_id"
echo "   GET  /api/webrtc/claims/{claim_id}/locations - Get all locations for claim"
echo "   GET  /api/webrtc/claims/{claim_id}/locations/doctor - Get doctor location for claim"
echo "   GET  /api/webrtc/claims/{claim_id}/locations/patient - Get patient location for claim"
echo ""
echo "🎯 Key Features:"
echo "   - Doctor and patient locations stored in single record"
echo "   - Linked to claim_id for easy retrieval"
echo "   - Includes latitude, longitude, accuracy, and address"
echo "   - Timestamps for when locations were recorded"
echo "   - Updates existing record when both doctor and patient locations are saved"
