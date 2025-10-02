# PDF Generation API Documentation

## Overview

The PDF Generation API provides comprehensive claim verification reports in PDF format with Google Maps integration, media data, and detailed claim information.

## Features

- **Comprehensive Claim Reports**: Full claim details with patient information, hospital details, medical information
- **Google Maps Integration**: Static map images showing patient location with latitude/longitude coordinates
- **Media Data**: Images, videos, recordings, and digital signatures
- **Location Verification**: Patient location data with accuracy information
- **Table Format**: Well-formatted tables for easy reading
- **Multiple PDF Types**: Full reports and simple summaries

## API Endpoints

### Base URL
```
http://localhost:5000/api/pdf
```

### 1. Health Check
**GET** `/pdf/health`

Check if the PDF service is running and configured properly.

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

### 2. Claim Data Preview
**GET** `/pdf/claim/{claim_number}/preview`

Preview the data that will be included in the PDF report.

**Parameters:**
- `claim_number` (path): The claim number to preview

**Response:**
```json
{
  "claim": {
    "id": 1,
    "claim_number": "CLM001",
    "patient_mobile": "9876543210",
    "hospital_city": "Mumbai",
    "hospital_state": "MH",
    "language": "English",
    "status": "open",
    "created_at": "2024-01-15T10:30:00"
  },
  "claim_details": {
    "patient_name": "John Doe",
    "age": 35,
    "hospital_name": "City Hospital",
    "diagnosis": "Fever",
    "treating_doctor": "Dr. Smith",
    "final_assessment": "Patient is stable",
    "conclusion_type": "Approved"
  },
  "location": {
    "patient_latitude": 19.0760,
    "patient_longitude": 72.8777,
    "patient_address": "Mumbai, Maharashtra, India",
    "patient_location_accuracy": 10.5
  },
  "media_summary": {
    "recordings_count": 2,
    "images_count": 5,
    "signatures_count": 1,
    "meetings_count": 1
  }
}
```

### 3. Full Claim Report PDF
**GET** `/pdf/claim/{claim_number}/report`

Generate a comprehensive PDF report for a claim.

**Parameters:**
- `claim_number` (path): The claim number to generate report for
- `include_images` (query, optional): Whether to include images in PDF (default: true)
- `include_maps` (query, optional): Whether to include Google Maps in PDF (default: true)

**Response:**
- Content-Type: `application/pdf`
- Content-Disposition: `attachment; filename=claim_report_{claim_number}.pdf`

**Example:**
```bash
curl -X GET "http://localhost:5000/api/pdf/claim/CLM001/report?include_images=true&include_maps=true" \
     -o claim_report_CLM001.pdf
```

### 4. Simple Claim Summary PDF
**GET** `/pdf/claim/{claim_number}/simple`

Generate a simple PDF summary for a claim.

**Parameters:**
- `claim_number` (path): The claim number to generate summary for

**Response:**
- Content-Type: `application/pdf`
- Content-Disposition: `attachment; filename=claim_summary_{claim_number}.pdf`

**Example:**
```bash
curl -X GET "http://localhost:5000/api/pdf/claim/CLM001/simple" \
     -o claim_summary_CLM001.pdf
```

## PDF Content Structure

### 1. Report Header
- Report title and metadata
- Generation timestamp
- Report ID
- Verification status

### 2. Claim Information
- Basic claim details (claim number, patient mobile, hospital location, etc.)
- Claim status and creation date

### 3. Claim Details
- **Patient Information**: Name, age, relationship, mobile number, insured name
- **Hospital Information**: Hospital name, location, admission/discharge dates, diagnosis
- **Medical Details**: Tests, treatments, previous medical history
- **Assessment Information**: Final assessment, conclusion, investigating doctor

### 4. Location Verification
- Patient coordinates (latitude/longitude)
- Patient address
- Location accuracy
- **Google Maps Integration**: Static map image showing patient location

### 5. Media Data
- **Images**: Screenshots, selfies, medical images with previews
- **Videos/Recordings**: Video recordings with duration and file information
- **Signatures**: Digital signatures from doctors and patients
- **Meeting Information**: Video call details and session information

## Configuration

### Environment Variables

```bash
# Google Maps API Key (required for map integration)
GOOGLE_MAPS_API_KEY=AIzaSyBjCExT250iDt5eihZ9k3S-MDY234jWeoI

# Base URL for file access
BASE_URL=http://localhost:5000
```

### Dependencies

The following Python packages are required:
- `reportlab` - PDF generation
- `requests` - HTTP requests for Google Maps API
- `fastapi` - Web framework
- `sqlalchemy` - Database ORM

## Testing

### 1. Quick Test
```bash
python test_pdf_simple.py
```

### 2. Comprehensive Test
```bash
python test_pdf_api.py
```

### 3. cURL Test
```bash
./test_pdf_curl.sh
```

## Error Handling

### Common Error Responses

**404 Not Found:**
```json
{
  "detail": "Claim CLM001 not found"
}
```

**500 Internal Server Error:**
```json
{
  "detail": "Error generating PDF: [error message]"
}
```

### Troubleshooting

1. **Google Maps not showing**: Check if `GOOGLE_MAPS_API_KEY` is set correctly
2. **Images not loading**: Verify that image URLs are accessible
3. **PDF generation fails**: Check database connection and claim data availability
4. **Large PDF files**: Consider using `include_images=false` for smaller files

## Examples

### Python Example
```python
import requests

# Generate PDF report
response = requests.get(
    "http://localhost:5000/api/pdf/claim/CLM001/report",
    params={"include_images": True, "include_maps": True}
)

if response.status_code == 200:
    with open("claim_report.pdf", "wb") as f:
        f.write(response.content)
    print("PDF generated successfully")
else:
    print(f"Error: {response.status_code} - {response.text}")
```

### JavaScript Example
```javascript
// Generate PDF report
fetch('/api/pdf/claim/CLM001/report?include_images=true&include_maps=true')
  .then(response => {
    if (response.ok) {
      return response.blob();
    }
    throw new Error('PDF generation failed');
  })
  .then(blob => {
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'claim_report_CLM001.pdf';
    a.click();
  })
  .catch(error => console.error('Error:', error));
```

## Security Considerations

1. **API Key Protection**: Keep Google Maps API key secure and use environment variables
2. **Access Control**: Implement authentication for production use
3. **File Access**: Ensure proper file permissions for generated PDFs
4. **Rate Limiting**: Consider implementing rate limiting for PDF generation

## Performance Notes

1. **PDF Size**: Full reports with images can be large (1-10MB)
2. **Generation Time**: Complex reports may take 5-30 seconds to generate
3. **Caching**: Consider caching frequently accessed PDFs
4. **Async Processing**: For large reports, consider background processing

## Support

For issues or questions:
1. Check the health endpoint: `/api/pdf/health`
2. Review error logs in the backend
3. Test with the provided test scripts
4. Verify claim data exists in the database
