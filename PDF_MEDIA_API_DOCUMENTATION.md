# PDF Generation with Media & Location API Documentation

## Overview

This document describes the PDF generation API that creates comprehensive claim reports with:
- Media data (images and recordings) with download links
- Location information with Google Maps visualization
- Claim details and patient information

## Google Maps API Key

The API uses Google Maps Static API to display location maps in the PDF.

**API Key:** `AIzaSyBjCExT250iDt5eihZ9k3S-MDY234jWeoI`

This key is configured in:
1. Environment variable: `GOOGLE_MAPS_API_KEY`
2. Hardcoded fallback in `/backend/app/api/routers/pdf.py`

## API Endpoints

### 1. Generate Full PDF Report

**Endpoint:** `GET /api/pdf/claim/{claim_number}/report`

Generates a comprehensive PDF report with all claim data, media, and location maps.

**Parameters:**
- `claim_number` (path): The claim number (e.g., "CLAIM001")
- `include_images` (query, optional): Include images in PDF (default: true)
- `include_maps` (query, optional): Include Google Maps in PDF (default: true)

**Response:**
- Content-Type: `application/pdf`
- File download with name: `claim_report_{claim_number}.pdf`

**Example:**
```bash
curl -X GET "http://localhost:5000/api/pdf/claim/CLAIM001/report?include_images=true&include_maps=true" \
  -H "accept: application/pdf" \
  --output claim_report.pdf
```

### 2. Generate Simple PDF Report

**Endpoint:** `GET /api/pdf/claim/{claim_number}/simple`

Generates a simplified PDF report.

**Parameters:**
- `claim_number` (path): The claim number

**Response:**
- Content-Type: `application/pdf`
- File download with name: `claim_summary_{claim_number}.pdf`

**Example:**
```bash
curl -X GET "http://localhost:5000/api/pdf/claim/CLAIM001/simple" \
  -H "accept: application/pdf" \
  --output claim_summary.pdf
```

### 3. Preview Claim Data

**Endpoint:** `GET /api/pdf/claim/{claim_number}/preview`

Preview the data that will be included in the PDF (JSON format).

**Parameters:**
- `claim_number` (path): The claim number

**Response:**
```json
{
  "claim": {
    "id": 1,
    "claim_number": "CLAIM001",
    "patient_mobile": "1234567890",
    "hospital_city": "Mumbai",
    "hospital_state": "MH",
    "language": "en",
    "status": "open",
    "created_at": "2025-09-30T10:00:00"
  },
  "claim_details": {
    "patient_name": "John Doe",
    "age": 35,
    "hospital_name": "City Hospital",
    "diagnosis": "Fever",
    "treating_doctor": "Dr. Smith",
    "final_assessment": "Recovered",
    "conclusion_type": "Positive"
  },
  "location": {
    "patient_latitude": 19.0760,
    "patient_longitude": 72.8777,
    "patient_address": "Mumbai, Maharashtra",
    "patient_location_accuracy": 10.5
  },
  "media_summary": {
    "recordings_count": 2,
    "images_count": 3,
    "signatures_count": 0,
    "meetings_count": 1
  }
}
```

**Example:**
```bash
curl -X GET "http://localhost:5000/api/pdf/claim/CLAIM001/preview" \
  -H "accept: application/json"
```

### 4. Health Check

**Endpoint:** `GET /api/pdf/health`

Check the health status of the PDF service.

**Response:**
```json
{
  "status": "healthy",
  "google_maps_api_configured": true,
  "service": "PDF Generation Service",
  "endpoints": [
    "/pdf/claim/{claim_number}/report - Full claim report PDF",
    "/pdf/claim/{claim_number}/simple - Simple claim summary PDF",
    "/pdf/claim/{claim_number}/preview - Preview claim data as JSON",
    "/pdf/health - Service health check"
  ]
}
```

**Example:**
```bash
curl -X GET "http://localhost:5000/api/pdf/health"
```

## WebRTC Media Endpoints

These endpoints are used by the PDF generator to fetch media data.

### 1. Get All Media for a Claim

**Endpoint:** `GET /api/webrtc/claims/{claim_id}/media`

Fetches all media (images, recordings, and location) for a claim.

**Response:**
```json
{
  "claim_id": 1,
  "images": [
    {
      "id": 1,
      "image_type": "doctor_selfie",
      "image_format": "png",
      "file_size_bytes": 150000,
      "captured_at": "2025-09-30T10:30:00",
      "view_url": "http://localhost:5000/uploads/claim_1/images/doctor_selfie_123.png",
      "download_url": "/api/webrtc/images/1/download"
    }
  ],
  "recordings": [
    {
      "id": 1,
      "recording_type": "screen",
      "video_format": "webm",
      "duration_sec": 120,
      "file_size_bytes": 5000000,
      "created_at": "2025-09-30T10:35:00",
      "view_url": "http://localhost:5000/uploads/claim_1/videos/recording_123.webm",
      "download_url": "/api/webrtc/recordings/1/download"
    }
  ],
  "location": {
    "doctor_latitude": 19.0760,
    "doctor_longitude": 72.8777,
    "doctor_address": "Mumbai, Maharashtra",
    "patient_latitude": 19.0850,
    "patient_longitude": 72.8900,
    "patient_address": "Andheri, Mumbai",
    "distance_km": 2.5
  },
  "total_images": 1,
  "total_recordings": 1,
  "has_location": true
}
```

### 2. Get Images Only

**Endpoint:** `GET /api/webrtc/claims/{claim_id}/images`

Fetches only images for a claim.

### 3. Get Recordings Only

**Endpoint:** `GET /api/webrtc/claims/{claim_id}/recordings`

Fetches only recordings for a claim.

### 4. Get Location Data

**Endpoint:** `GET /api/webrtc/claims/{claim_id}/locations`

Fetches location data for a claim.

## PDF Content Structure

The generated PDF includes the following sections:

### 1. Claim Information
- Claim Number
- Patient Mobile
- Hospital City & State
- Language
- Status
- Created Date

### 2. Patient & Medical Details (if available)
- Patient Name
- Age
- Hospital Name
- Diagnosis
- Treating Doctor
- Admission/Discharge Dates
- Final Assessment
- Conclusion Type

### 3. Location Information with Map
- Doctor Location (Latitude, Longitude, Address, Timestamp)
- Patient Location (Latitude, Longitude, Address, Timestamp)
- Distance between locations
- **Google Maps visualization:**
  - If both locations exist: Shows both markers (D for Doctor, P for Patient) with a line connecting them
  - If only one location exists: Shows single marker
  - Map zoom level: 12-15 (depending on number of markers)
  - Map size: 600x400 pixels

### 4. Images Section
Table showing:
- Serial Number
- Image Type (doctor_selfie, patient_image, etc.)
- Format (png, jpg, etc.)
- File Size (in KB)
- Captured Timestamp
- **Download Link** (clickable in PDF)

### 5. Video Recordings Section
Table showing:
- Serial Number
- Recording Type (S3 Recording, screen, camera, etc.)
- Format (webm, mp4, etc.)
- Duration (in seconds)
- File Size (in MB)
- Created Timestamp
- **Download Link** (clickable in PDF)

### 6. Meeting Information
- Meeting Room Name
- Session ID
- Status
- Created Timestamp

### 7. Footer
- PDF generation timestamp

## Data Flow

```mermaid
graph TD
    A[API Request: /pdf/claim/{claim_number}/report] --> B[Fetch Claim by claim_number]
    B --> C[Fetch Claim Details]
    B --> D[Fetch Images from Images table]
    B --> E[Fetch Recordings from Recording & MeetingVideo tables]
    B --> F[Fetch Location from Location table]
    B --> G[Fetch Meetings from Meeting table]
    
    C --> H[PDF Generator Service]
    D --> H
    E --> H
    F --> H
    G --> H
    
    F --> I[Google Maps API]
    I --> J[Static Map Image]
    J --> H
    
    H --> K[Generate PDF with ReportLab]
    K --> L[Return PDF File]
```

## Testing

Use the provided test script to test the PDF generation:

```bash
python test_pdf_with_media.py
```

The test script will:
1. Check backend health
2. Fetch media data from WebRTC endpoints
3. Preview claim data
4. Generate full PDF report with maps
5. Generate simple PDF report

## Environment Configuration

Add to `.env` file:

```env
GOOGLE_MAPS_API_KEY=AIzaSyBjCExT250iDt5eihZ9k3S-MDY234jWeoI
BASE_URL=http://localhost:5000
```

## Dependencies

Required Python packages (add to `requirements.txt`):

```txt
reportlab>=4.0.0
requests>=2.31.0
sqlalchemy>=2.0.0
```

## Error Handling

The API returns appropriate HTTP status codes:

- `200 OK`: PDF generated successfully
- `404 NOT FOUND`: Claim not found
- `500 INTERNAL SERVER ERROR`: Error during PDF generation

Error response format:
```json
{
  "detail": "Error message description"
}
```

## Notes

1. **Google Maps API Key**: The key is configured with a fallback in the code. For production, use environment variables.

2. **Download Links**: All media download links in the PDF are clickable and point to the appropriate API endpoints.

3. **Location Maps**: 
   - Maps are embedded as images in the PDF
   - Requires internet connection during PDF generation to fetch maps
   - If Google Maps API fails, PDF still generates without the map

4. **File Size**: PDF size varies based on:
   - Number of images
   - Number of recordings
   - Inclusion of maps
   - Typical size: 500KB - 2MB

5. **Performance**: PDF generation typically takes 1-3 seconds depending on:
   - Amount of data
   - Google Maps API response time
   - Number of media items
