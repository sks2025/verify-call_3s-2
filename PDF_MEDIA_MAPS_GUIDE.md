# PDF Media Data & Google Maps Integration Guide

## Overview
The PDF generation API now shows all media data and Google Maps with patient location coordinates. This guide explains how the system works and what data is included in the PDFs.

## Features

### 📸 **Media Data Display**
- **Images**: All captured images with previews and metadata
- **Videos**: All screen recordings with file information
- **Location**: Patient location with Google Maps integration
- **Table Format**: Professional data presentation

### 🗺️ **Google Maps Integration**
- **API Key**: `AIzaSyBjCExT250iDt5eihZ9k3S-MDY234jWeoI`
- **Static Maps**: High-quality map images showing patient location
- **Coordinates**: Latitude and longitude display
- **Markers**: Red markers showing exact patient location

## Data Sources

### WebRTC API Integration
The PDF fetches rich data from: `/api/webrtc/claims/{claim_id}/media`

**Sample Data Structure:**
```json
{
    "claim_id": 123456654321,
    "images": [
        {
            "id": 77,
            "meeting_id": "c9b7a278",
            "claim_id": 123456654321,
            "user_id": "doctor_001",
            "user_name": "Dr. Smith",
            "image_format": "png",
            "image_type": "doctor_selfie",
            "file_size_bytes": 493332,
            "captured_at": "2025-09-29T12:19:39.948570",
            "view_url": "http://localhost:5000/uploads/images/claim_123456654321/doctor_selfie_123456654321_doctor_001_20250929_174939_b64dd560.png",
            "download_url": "/api/webrtc/images/77/download"
        }
    ],
    "recordings": [
        {
            "id": 23,
            "claim_id": 123456654321,
            "meeting_id": "c9b7a278",
            "user_id": "user_jecof8qlv3k",
            "user_name": "User user_jecof8qlv3k",
            "video_format": "webm",
            "duration_sec": 5.0,
            "created_at": "2025-09-29T12:20:02.373821",
            "mime_type": "video/webm",
            "file_size_bytes": 1187074,
            "filename": "recording_123456654321_user_jecof8qlv3k_20250929_175002_f304bf9b.webm",
            "view_url": "http://localhost:5000/uploads/recordings/claim_123456654321/recording_123456654321_user_jecof8qlv3k_20250929_175002_f304bf9b.webm",
            "recording_type": "screen"
        }
    ],
    "location": {
        "id": "c98b778e-6f6a-475c-9ec9-ea63a7d82dbc",
        "patient_latitude": 27.17796664,
        "patient_longitude": 75.71930921,
        "patient_address": "Chaumu, Rajasthan, India",
        "patient_location_timestamp": "2025-09-29T12:29:10.035212",
        "status": "active"
    },
    "total_images": 16,
    "total_recordings": 3,
    "has_location": true
}
```

## PDF Content Structure

### 1. **Report Header**
- Report title and metadata
- Generation timestamp
- Report ID and verification status

### 2. **Claim Information**
- Basic claim details (claim number, patient mobile, hospital location)
- Claim status and creation date

### 3. **Claim Details**
- Patient information, hospital details, medical information
- Assessment and conclusion data

### 4. **Location Verification with Google Maps**
- **Patient Coordinates**: Latitude and longitude display
- **Patient Address**: Full address information
- **Location Accuracy**: GPS accuracy in meters
- **Google Maps Image**: Static map showing patient location
- **Map Features**:
  - Center: Patient coordinates
  - Zoom: Level 16 (detailed view)
  - Size: 400x250 pixels
  - Marker: Red marker at patient location
  - API Key: `AIzaSyBjCExT250iDt5eihZ9k3S-MDY234jWeoI`

### 5. **Media Data Sections**

#### **Images Section**
- **Image Previews**: Actual image thumbnails embedded in PDF
- **Image Details**: ID, filename, type, user, timestamp
- **File Information**: Size, format, capture details
- **URLs**: View and download links

#### **Recordings Section**
- **Recording Details**: ID, filename, duration, file type
- **File Information**: Size, format, creation timestamp
- **Recording Type**: Screen recording, camera, etc.
- **URLs**: View and download links

## API Endpoints

### **PDF Generation**
```bash
# Generate full PDF with media data and maps
GET /api/claims/{claim_number}/pdf

# Generate PDF via PDF service
GET /api/pdf/claim/{claim_number}/report

# Preview data before PDF generation
GET /api/claims/{claim_number}/preview
```

### **WebRTC Media API**
```bash
# Get all media data for a claim
GET /api/webrtc/claims/{claim_id}/media
```

## Testing

### **Python Test Script**
```bash
python3 test_pdf_media_maps.py
```

### **cURL Test Script**
```bash
./test_pdf_curl_media.sh
```

### **Manual Testing**
```bash
# Test WebRTC media data
curl http://localhost:5000/api/webrtc/claims/123456654321/media

# Test claim preview
curl http://localhost:5000/api/claims/123456789/preview

# Generate PDF with media data
curl http://localhost:5000/api/claims/123456789/pdf -o report.pdf
```

## Google Maps Configuration

### **API Key**
```
AIzaSyBjCExT250iDt5eihZ9k3S-MDY234jWeoI
```

### **Map Parameters**
- **Center**: Patient latitude, longitude
- **Zoom**: 16 (detailed street level)
- **Size**: 400x250 pixels
- **Markers**: Red marker at patient location
- **Map Type**: Roadmap

### **Map URL Format**
```
https://maps.googleapis.com/maps/api/staticmap?
center={lat},{lng}&
zoom=16&
size=400x250&
markers=color:red%7C{lat},{lng}&
key={api_key}
```

## PDF Features

### **Image Display**
- ✅ **Thumbnails**: 2x1.5 inch image previews
- ✅ **Metadata**: File size, format, capture time
- ✅ **User Info**: Doctor/patient identification
- ✅ **URLs**: Clickable links to full images

### **Recording Display**
- ✅ **File Info**: Duration, size, format
- ✅ **Metadata**: Creation time, recording type
- ✅ **URLs**: Download and view links
- ✅ **User Info**: Recording user details

### **Location Display**
- ✅ **Coordinates**: Latitude and longitude
- ✅ **Address**: Full patient address
- ✅ **Google Maps**: Static map image
- ✅ **Accuracy**: GPS accuracy information

### **Table Format**
- ✅ **Professional Layout**: Clean, readable tables
- ✅ **Color Coding**: Headers and data sections
- ✅ **Grid Lines**: Clear table boundaries
- ✅ **Responsive**: Proper column widths

## Error Handling

### **Graceful Degradation**
- If WebRTC API fails, PDF still generates with available data
- If Google Maps API fails, PDF continues without map image
- If images fail to load, PDF shows metadata only

### **Fallback Options**
- Database fallback for basic claim data
- Default values for missing information
- Error messages in PDF for failed components

## Performance Considerations

### **File Sizes**
- **With Images**: 1-10MB (depending on number of images)
- **Without Images**: 100-500KB
- **Generation Time**: 5-30 seconds

### **Optimization**
- Images are resized for PDF display
- Maps are cached during generation
- Timeout handling for external APIs

## Troubleshooting

### **Common Issues**

1. **Empty Media Data**
   - Check WebRTC API: `/api/webrtc/claims/{claim_id}/media`
   - Verify claim ID mapping
   - Check database for media records

2. **Missing Google Maps**
   - Verify API key is correct
   - Check coordinates are valid
   - Test Maps API directly

3. **Large PDF Files**
   - Use `include_images=false` parameter
   - Check image file sizes
   - Consider image compression

### **Debug Steps**
1. Test WebRTC API directly
2. Check claim preview endpoint
3. Verify Google Maps API key
4. Test PDF generation with parameters

## Expected Results

### **Rich PDF Content**
- 📸 **16 Images**: All captured images with previews
- 🎥 **3 Recordings**: All video recordings with metadata
- 🗺️ **Google Maps**: Patient location with coordinates
- 📊 **Tables**: Professional data formatting
- 📍 **Location**: 27.17796664, 75.71930921 (Chaumu, Rajasthan, India)

### **File Output**
- **PDF Size**: 1-5MB (with images and maps)
- **Content**: Complete claim verification report
- **Format**: Professional table layout
- **Maps**: High-quality Google Maps images

The PDF now contains all the rich media data from the WebRTC API with Google Maps integration showing the exact patient location! 🎉📊🗺️

