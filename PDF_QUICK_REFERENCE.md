# PDF Generation API - Quick Reference Guide

## 🚀 Quick Start

### 1. Generate PDF with Media & Location Map

```bash
# Generate full PDF report
curl -X GET "http://localhost:5000/api/pdf/claim/CLAIM001/report" \
  --output claim_report.pdf

# Open the PDF
open claim_report.pdf  # macOS
# OR
xdg-open claim_report.pdf  # Linux
# OR
start claim_report.pdf  # Windows
```

### 2. Preview Data Before Generating PDF

```bash
# See what data will be in the PDF
curl -X GET "http://localhost:5000/api/pdf/claim/CLAIM001/preview" | json_pp
```

### 3. Get Media Data from WebRTC

```bash
# Get all media (images + recordings + location)
curl -X GET "http://localhost:5000/api/webrtc/claims/1/media" | json_pp

# Get only images
curl -X GET "http://localhost:5000/api/webrtc/claims/1/images" | json_pp

# Get only recordings
curl -X GET "http://localhost:5000/api/webrtc/claims/1/recordings" | json_pp

# Get location data
curl -X GET "http://localhost:5000/api/webrtc/claims/1/locations" | json_pp
```

## 📋 API Endpoints Summary

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/pdf/claim/{claim_number}/report` | GET | Full PDF report with media & maps |
| `/api/pdf/claim/{claim_number}/simple` | GET | Simple PDF summary |
| `/api/pdf/claim/{claim_number}/preview` | GET | Preview data (JSON) |
| `/api/pdf/health` | GET | Service health check |
| `/api/webrtc/claims/{claim_id}/media` | GET | All media for claim |
| `/api/webrtc/claims/{claim_id}/images` | GET | Images only |
| `/api/webrtc/claims/{claim_id}/recordings` | GET | Recordings only |
| `/api/webrtc/claims/{claim_id}/locations` | GET | Location data |

## 🗺️ Google Maps API Key

**API Key:** `AIzaSyBjCExT250iDt5eihZ9k3S-MDY234jWeoI`

Configured in:
- Environment: `GOOGLE_MAPS_API_KEY`
- Fallback: `/backend/app/api/routers/pdf.py`

## 📄 PDF Content

The PDF includes:

1. ✅ **Claim Information** (claim number, patient mobile, hospital, status)
2. ✅ **Patient & Medical Details** (name, age, diagnosis, doctor, assessment)
3. ✅ **Location with Map**
   - Doctor & Patient coordinates
   - Google Maps visualization
   - Distance calculation
4. ✅ **Images Table** with download links
5. ✅ **Recordings Table** with download links
6. ✅ **Meeting Information**

## 🧪 Testing

### Using Python Test Script

```bash
python test_pdf_with_media.py
```

### Using cURL

```bash
# 1. Check health
curl http://localhost:5000/api/pdf/health

# 2. Generate PDF
curl -X GET "http://localhost:5000/api/pdf/claim/CLAIM001/report" --output report.pdf

# 3. Preview data
curl http://localhost:5000/api/pdf/claim/CLAIM001/preview
```

### Using Postman

1. **Import Collection:**
   - Method: GET
   - URL: `http://localhost:5000/api/pdf/claim/CLAIM001/report`
   - Headers: `Accept: application/pdf`
   - Save Response: Choose location to save PDF

2. **Test with Parameters:**
   ```
   URL: http://localhost:5000/api/pdf/claim/CLAIM001/report?include_images=true&include_maps=true
   ```

## 💡 Common Use Cases

### 1. Generate PDF for a Specific Claim

```python
import requests

claim_number = "CLAIM001"
response = requests.get(f"http://localhost:5000/api/pdf/claim/{claim_number}/report")

if response.status_code == 200:
    with open(f"claim_{claim_number}.pdf", "wb") as f:
        f.write(response.content)
    print("PDF generated successfully!")
```

### 2. Get Media Data for Display

```python
import requests

claim_id = 1
response = requests.get(f"http://localhost:5000/api/webrtc/claims/{claim_id}/media")

if response.status_code == 200:
    data = response.json()
    print(f"Images: {data['total_images']}")
    print(f"Recordings: {data['total_recordings']}")
    
    # Display download links
    for img in data['images']:
        print(f"Image: {img['view_url']}")
        print(f"Download: {img['download_url']}")
```

### 3. Check Location Data

```python
import requests

claim_id = 1
response = requests.get(f"http://localhost:5000/api/webrtc/claims/{claim_id}/locations")

if response.status_code == 200:
    locations = response.json()
    for loc in locations:
        if loc.get('doctor_latitude'):
            print(f"Doctor: ({loc['doctor_latitude']}, {loc['doctor_longitude']})")
        if loc.get('patient_latitude'):
            print(f"Patient: ({loc['patient_latitude']}, {loc['patient_longitude']})")
        if loc.get('distance_km'):
            print(f"Distance: {loc['distance_km']} km")
```

## 🔧 Troubleshooting

### PDF Generation Fails

**Issue:** Error 404 - Claim not found

**Solution:**
```bash
# Check if claim exists
curl http://localhost:5000/api/claims/by-number/CLAIM001

# Verify claim has data
curl http://localhost:5000/api/pdf/claim/CLAIM001/preview
```

### No Map in PDF

**Issue:** Location map not showing

**Possible Causes:**
1. No location data in database
2. Google Maps API key not configured
3. Internet connection issue during PDF generation

**Solution:**
```bash
# Check location data
curl http://localhost:5000/api/webrtc/claims/1/locations

# Check Google Maps API configuration
curl http://localhost:5000/api/pdf/health
```

### Media Links Not Working

**Issue:** Download links in PDF don't work

**Solution:**
- Ensure backend is running
- Check BASE_URL in environment: `http://localhost:5000`
- Verify media files exist in uploads directory

## 📊 Response Examples

### Preview Response

```json
{
  "claim": {
    "id": 1,
    "claim_number": "CLAIM001",
    "patient_mobile": "1234567890",
    "status": "open"
  },
  "claim_details": {
    "patient_name": "John Doe",
    "age": 35,
    "diagnosis": "Fever"
  },
  "location": {
    "patient_latitude": 19.0760,
    "patient_longitude": 72.8777
  },
  "media_summary": {
    "recordings_count": 2,
    "images_count": 3
  }
}
```

### Media Response

```json
{
  "claim_id": 1,
  "images": [
    {
      "id": 1,
      "image_type": "doctor_selfie",
      "view_url": "http://localhost:5000/uploads/claim_1/images/doctor_selfie.png",
      "download_url": "/api/webrtc/images/1/download"
    }
  ],
  "recordings": [
    {
      "id": 1,
      "recording_type": "screen",
      "view_url": "http://localhost:5000/uploads/claim_1/videos/recording.webm",
      "download_url": "/api/webrtc/recordings/1/download"
    }
  ],
  "location": {
    "doctor_latitude": 19.0760,
    "doctor_longitude": 72.8777,
    "patient_latitude": 19.0850,
    "patient_longitude": 72.8900,
    "distance_km": 2.5
  }
}
```

## 🌐 Frontend Integration

### React/Next.js Example

```typescript
// Download PDF
const downloadPDF = async (claimNumber: string) => {
  const response = await fetch(
    `http://localhost:5000/api/pdf/claim/${claimNumber}/report`
  );
  
  if (response.ok) {
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `claim_${claimNumber}.pdf`;
    a.click();
  }
};

// Get media data
const getMediaData = async (claimId: number) => {
  const response = await fetch(
    `http://localhost:5000/api/webrtc/claims/${claimId}/media`
  );
  
  if (response.ok) {
    const data = await response.json();
    return data;
  }
};
```

### Display in Browser

```html
<!-- Preview PDF in iframe -->
<iframe 
  src="http://localhost:5000/api/pdf/claim/CLAIM001/report" 
  width="100%" 
  height="600px"
></iframe>

<!-- Download button -->
<a 
  href="http://localhost:5000/api/pdf/claim/CLAIM001/report" 
  download="claim_report.pdf"
>
  Download PDF
</a>
```

## 📝 Notes

1. **Claim Number vs Claim ID:**
   - PDF endpoints use `claim_number` (string, e.g., "CLAIM001")
   - WebRTC endpoints use `claim_id` (integer, e.g., 1)

2. **Map Display:**
   - Shows both doctor and patient locations if available
   - Displays line connecting locations
   - Marker labels: "D" for Doctor, "P" for Patient

3. **Download Links:**
   - All links in PDF are clickable
   - Work when PDF is opened if backend is running

4. **File Size:**
   - Typical PDF size: 500KB - 2MB
   - Depends on number of images/recordings

5. **Performance:**
   - PDF generation: 1-3 seconds
   - Google Maps API: ~500ms
   - Total: ~2-4 seconds

## 🔗 Related Documentation

- Full API Documentation: `PDF_MEDIA_API_DOCUMENTATION.md`
- WebRTC Router: `backend/app/api/routers/webrtc.py`
- PDF Generator Service: `backend/app/services/pdf_generator.py`
- Test Script: `test_pdf_with_media.py`
