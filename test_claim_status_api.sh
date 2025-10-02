#!/bin/bash

# Test script for claim status API endpoints

echo "🧪 Testing Claim Status API Endpoints"
echo "====================================="

BASE_URL="http://localhost:5000/api/webrtc"
CLAIM_NUMBER="123456654321"

echo ""
echo "1. Testing GET claim status..."
curl -X GET "${BASE_URL}/claims/${CLAIM_NUMBER}/status" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer test_token" \
  -w "\nHTTP Status: %{http_code}\n" \
  -s

echo ""
echo "2. Testing PUT claim status update..."
curl -X PUT "${BASE_URL}/claims/${CLAIM_NUMBER}/status" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer test_token" \
  -d '{
    "status": "call_completed",
    "claim_id": 6
  }' \
  -w "\nHTTP Status: %{http_code}\n" \
  -s

echo ""
echo "3. Testing GET claim status after update..."
curl -X GET "${BASE_URL}/claims/${CLAIM_NUMBER}/status" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer test_token" \
  -w "\nHTTP Status: %{http_code}\n" \
  -s

echo ""
echo "✅ API Test Complete!"
