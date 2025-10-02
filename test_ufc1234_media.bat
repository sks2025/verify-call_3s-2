@echo off
echo Testing backend endpoints for claim UFC1234...
echo.

echo 1. Checking /api/webrtc/claims/UFC1234/media
curl -s http://localhost:5000/api/webrtc/claims/UFC1234/media
echo.
echo.

echo 2. Checking /api/webrtc/claims/UFC1234/images
curl -s http://localhost:5000/api/webrtc/claims/UFC1234/images
echo.
echo.

echo 3. Checking /api/webrtc/claims/UFC1234/recordings
curl -s http://localhost:5000/api/webrtc/claims/UFC1234/recordings
echo.
echo.

echo 4. Checking /api/webrtc/claims/UFC1234/locations
curl -s http://localhost:5000/api/webrtc/claims/UFC1234/locations
echo.
echo.

echo Done!
pause

