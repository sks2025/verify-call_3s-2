#!/bin/bash
# Test script to check media for claim UFC1234

echo "Testing backend endpoints for claim UFC1234..."
echo ""

echo "1. Checking /api/webrtc/claims/UFC1234/media"
curl -s http://localhost:5000/api/webrtc/claims/UFC1234/media | python -m json.tool || echo "Error or no data"
echo ""

echo "2. Checking /api/webrtc/claims/UFC1234/images"
curl -s http://localhost:5000/api/webrtc/claims/UFC1234/images | python -m json.tool || echo "Error or no data"
echo ""

echo "3. Checking /api/webrtc/claims/UFC1234/recordings"
curl -s http://localhost:5000/api/webrtc/claims/UFC1234/recordings | python -m json.tool || echo "Error or no data"
echo ""

echo "4. Checking /api/webrtc/claims/UFC1234/locations"
curl -s http://localhost:5000/api/webrtc/claims/UFC1234/locations | python -m json.tool || echo "Error or no data"
echo ""

echo "Done!"

