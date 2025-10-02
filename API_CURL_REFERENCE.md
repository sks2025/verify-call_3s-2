# 🚀 Media APIs - cURL Reference

## 📋 Quick Reference

**Base URL:** `http://localhost:5000/api/webrtc`  
**Claim ID:** `123456` (replace with your actual claim ID)

---

## 🖼️ IMAGE APIs

### Get All Images for a Claim
```bash
curl -X GET "http://localhost:5000/api/webrtc/claims/123456/images" \
  -H "Accept: application/json"
```

### View Specific Image (in browser)
```bash
curl -X GET "http://localhost:5000/api/webrtc/images/52/view" \
  -H "Accept: image/*"
```

### Download Specific Image
```bash
curl -X GET "http://localhost:5000/api/webrtc/images/52/download" \
  -H "Accept: image/*" \
  -o "image_52.png"
```

---

## 🎥 RECORDING APIs

### Get All Recordings for a Claim
```bash
curl -X GET "http://localhost:5000/api/webrtc/claims/123456/recordings" \
  -H "Accept: application/json"
```

### View Specific Recording (in browser)
```bash
curl -X GET "http://localhost:5000/api/webrtc/recordings/7/view" \
  -H "Accept: video/*"
```

### Download Specific Recording
```bash
curl -X GET "http://localhost:5000/api/webrtc/recordings/7/download" \
  -H "Accept: video/*" \
  -o "recording_7.webm"
```

---

## 📍 LOCATION APIs

### Get All Location Data
```bash
curl -X GET "http://localhost:5000/api/webrtc/claims/123456/locations" \
  -H "Accept: application/json"
```

### Get Doctor Location Only
```bash
curl -X GET "http://localhost:5000/api/webrtc/claims/123456/locations/doctor" \
  -H "Accept: application/json"
```

### Get Patient Location Only
```bash
curl -X GET "http://localhost:5000/api/webrtc/claims/123456/locations/patient" \
  -H "Accept: application/json"
```

---

## 🎯 COMPLETE MEDIA API

### Get Everything (Images + Recordings + Location)
```bash
curl -X GET "http://localhost:5000/api/webrtc/claims/123456/media" \
  -H "Accept: application/json"
```

---

## 💾 SAVE APIs

### Save Location Data
```bash
curl -X POST "http://localhost:5000/api/webrtc/locations/save" \
  -H "Content-Type: application/json" \
  -d '{
    "claim_id": 123456,
    "user_role": "doctor",
    "latitude": 37.7749,
    "longitude": -122.4194,
    "accuracy": 10.5,
    "address": "San Francisco, CA"
  }'
```

### Capture Dual Images
```bash
curl -X POST "http://localhost:5000/api/webrtc/images/capture-dual" \
  -H "Content-Type: application/json" \
  -d '{
    "meeting_id": "test_meeting_123",
    "claim_id": 123456,
    "doctor_image_data": "base64_encoded_image_data",
    "patient_image_data": "base64_encoded_image_data",
    "doctor_user_id": "doctor_001",
    "doctor_user_name": "Dr. Smith",
    "patient_user_id": "patient_001",
    "patient_user_name": "Patient"
  }'
```

### Save Video Recording
```bash
curl -X POST "http://localhost:5000/api/webrtc/recordings/save" \
  -H "Content-Type: application/json" \
  -d '{
    "meeting_id": "test_meeting_123",
    "claim_id": 123456,
    "user_id": "doctor_001",
    "user_name": "Dr. Smith",
    "video_data": "base64_encoded_video_data",
    "video_format": "webm",
    "duration_seconds": 10.5,
    "recording_type": "screen"
  }'
```

---

## 🔧 Advanced cURL Options

### With Response Headers
```bash
curl -i -X GET "http://localhost:5000/api/webrtc/claims/123456/images"
```

### With Verbose Output
```bash
curl -v -X GET "http://localhost:5000/api/webrtc/claims/123456/images"
```

### With Response Time
```bash
curl -w "Response Time: %{time_total}s\n" -X GET "http://localhost:5000/api/webrtc/claims/123456/images"
```

### Save Response to File
```bash
curl -X GET "http://localhost:5000/api/webrtc/claims/123456/images" \
  -o "images_response.json"
```

### Pretty Print JSON Response
```bash
curl -X GET "http://localhost:5000/api/webrtc/claims/123456/images" \
  | python3 -m json.tool
```

---

## 📊 Response Examples

### Images Response
```json
[
  {
    "id": 52,
    "meeting_id": "a104408c",
    "claim_id": 123456,
    "user_id": "doctor_001",
    "user_name": "Dr. Smith",
    "image_format": "png",
    "image_type": "doctor_selfie",
    "file_size_bytes": 722920,
    "captured_at": "2025-09-29T06:50:40.290837",
    "view_url": "/api/webrtc/images/52/view",
    "download_url": "/api/webrtc/images/52/download"
  }
]
```

### Complete Media Response
```json
{
  "claim_id": 123456,
  "images": [...],
  "recordings": [...],
  "location": {
    "doctor_latitude": 27.17764328,
    "doctor_longitude": 75.71939132,
    "doctor_address": "Chaumu, Rajasthan, India",
    "patient_latitude": 27.17764328,
    "patient_longitude": 75.71939132,
    "patient_address": "Chaumu, Rajasthan, India"
  },
  "total_images": 6,
  "total_recordings": 4,
  "has_location": true
}
```

---

## 🎉 All APIs Ready!

✅ **Images** - View and download with proper URLs  
✅ **Recordings** - View and download with proper URLs  
✅ **Location** - Doctor and patient location data  
✅ **Complete Media** - Everything in one API call  
✅ **Save APIs** - Create new images, recordings, and locations  

**All APIs are production-ready and tested!** 🚀
