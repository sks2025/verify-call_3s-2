# PDF Generation API Documentation

## Overview

The PDF Generation API allows you to generate comprehensive claim verification reports directly from your database without relying on external APIs. The generated PDFs include all claim details, media files, recordings, signatures, images, and location data.

## Features

- ✅ **Database-driven**: Fetches data directly from your local database
- ✅ **Comprehensive reports**: Includes all claim information, media, and location data
- ✅ **Google Maps integration**: Shows patient location with map visualization
- ✅ **Multiple endpoints**: Download, preview, and status checking
- ✅ **Error handling**: Proper error responses and validation
- ✅ **Image previews**: Embeds image thumbnails in the PDF when possible

## API Endpoints

### 1. Generate PDF (Download)
**GET** `/api/claims/{claim_number}/pdf`

Generates and downloads a PDF report for the specified claim.

**Parameters:**
- `claim_number` (path): The claim number to generate PDF for
- `google_api_key` (query, optional): Google Maps API key for location visualization

**Response:**
- `200 OK`: PDF file as attachment
- `404 Not Found`: Claim not found
- `500 Internal Server Error`: PDF generation error

**Example:**
```bash
curl -o "claim_report.pdf" "http://localhost:8000/api/claims/CLM-2024-001/pdf"
```

### 2. Preview PDF (Inline)
**GET** `/api/claims/{claim_number}/pdf/preview`

Generates and displays a PDF report inline in the browser.

**Parameters:**
- `claim_number` (path): The claim number to generate PDF for
- `google_api_key` (query, optional): Google Maps API key for location visualization

**Response:**
- `200 OK`: PDF file for inline viewing
- `404 Not Found`: Claim not found
- `500 Internal Server Error`: PDF generation error

**Example:**
```bash
curl "http://localhost:8000/api/claims/CLM-2024-001/pdf/preview"
```

### 3. Check PDF Generation Status
**GET** `/api/claims/{claim_number}/pdf/status`

Checks if a PDF can be generated for a claim and returns available data information.

**Parameters:**
- `claim_number` (path): The claim number to check

**Response:**
```json
{
  "claim_number": "CLM-2024-001",
  "claim_exists": true,
  "claim_status": "open",
  "created_at": "2024-01-15T10:30:00",
  "data_available": {
    "claim_details": true,
    "meetings": true,
    "recordings": true,
    "images": true,
    "location_data": true
  },
  "counts": {
    "claim_details": 1,
    "meetings": 2,
    "recordings": 1,
    "images": 3,
    "location_data": 1
  },
  "can_generate_pdf": true
}
```

**Example:**
```bash
curl "http://localhost:8000/api/claims/CLM-2024-001/pdf/status"
```

## PDF Content

The generated PDF includes the following sections:

### 1. Header
- VerifyCall branding
- Report title and generation timestamp
- Verification status

### 2. Claim Information
- Claim number, patient mobile, hospital location
- Language, status, and creation date

### 3. Claim Details
- All detailed information from the claim_details table
- Patient information, medical details, policy information

### 4. Video Verification Details
- Meeting information (session ID, room name, patient name)
- Procedure details and meeting status

### 5. Recording Information
- Recording details with clickable URLs
- Duration, file type, and creation timestamps
- Local file URLs and S3 URLs

### 6. Captured Images
- Image metadata with preview thumbnails
- Clickable URLs for full-size images
- Capturer information and timestamps

### 7. Digital Signatures
- Signature metadata with preview images
- Clickable URLs for signature files
- Signer information

### 8. Patient Location
- GPS coordinates and address information
- Google Maps visualization (if API key provided)
- Location accuracy and timestamps

## Configuration

### Environment Variables

Add these to your `.env` file:

```bash
# Optional: Google Maps API key for location visualization
GOOGLE_MAPS_API_KEY=your_google_maps_api_key_here

# Optional: Base URL for generating full URLs to media files
BASE_URL=http://localhost:8000
```

### Google Maps Integration

To enable Google Maps visualization in PDFs:

1. Get a Google Maps API key from [Google Cloud Console](https://console.cloud.google.com/)
2. Enable the "Maps Static API"
3. Set the `GOOGLE_MAPS_API_KEY` environment variable
4. The API will automatically include map images for patient locations

## Testing

Use the provided test script to verify the API:

```bash
python test_pdf_generation.py
```

The test script will:
1. List available claims
2. Check PDF generation status
3. Test PDF download
4. Test PDF preview
5. Provide detailed results

## Error Handling

The API provides detailed error messages:

- **404 Not Found**: Claim doesn't exist in the database
- **500 Internal Server Error**: PDF generation failed (check logs for details)

Common issues:
- Missing claim data: The PDF will still generate but with limited content
- Network issues: Image fetching may fail, but PDF generation continues
- Invalid Google Maps API key: Maps won't be included, but PDF generates successfully

## Database Requirements

The API works with the following database tables:
- `claims`: Main claim information
- `claim_details`: Detailed claim information
- `meetings`: Video meeting information
- `recordings`: Video recording data
- `images`: Captured images
- `locations`: GPS location data
- `media_recordings`, `media_signatures`, `media_images`, `media_location_data`: Additional media tables

## Performance Considerations

- PDF generation is synchronous and may take a few seconds for claims with many media files
- Image fetching is done with a 10-second timeout
- Large images are automatically resized for PDF inclusion
- Consider implementing caching for frequently accessed PDFs

## Security

- No authentication is currently implemented (add as needed)
- PDFs contain sensitive claim information - ensure proper access controls
- Google Maps API key should be kept secure and not exposed to clients

## Troubleshooting

### Common Issues

1. **"Claim not found" error**
   - Verify the claim number exists in the database
   - Check the claims table for valid claim numbers

2. **PDF generation fails**
   - Check server logs for detailed error messages
   - Ensure all required dependencies are installed
   - Verify database connectivity

3. **Images not showing in PDF**
   - Check if image URLs are accessible
   - Verify the BASE_URL configuration
   - Check network connectivity for external images

4. **Google Maps not showing**
   - Verify the Google Maps API key is valid
   - Ensure the Maps Static API is enabled
   - Check if coordinates are valid (not null/zero)

### Debug Mode

To enable debug logging, set the log level in your FastAPI application:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Examples

### Generate PDF for a specific claim
```bash
# Download PDF
curl -o "report.pdf" "http://localhost:8000/api/claims/CLM-2024-001/pdf"

# Preview PDF in browser
open "http://localhost:8000/api/claims/CLM-2024-001/pdf/preview"

# Check status first
curl "http://localhost:8000/api/claims/CLM-2024-001/pdf/status"
```

### Using with Google Maps
```bash
curl -o "report.pdf" "http://localhost:8000/api/claims/CLM-2024-001/pdf?google_api_key=YOUR_API_KEY"
```

### Frontend Integration
```javascript
// Download PDF
const response = await fetch(`/api/claims/${claimNumber}/pdf`);
const blob = await response.blob();
const url = window.URL.createObjectURL(blob);
const a = document.createElement('a');
a.href = url;
a.download = `claim_report_${claimNumber}.pdf`;
a.click();

// Preview PDF
window.open(`/api/claims/${claimNumber}/pdf/preview`, '_blank');
```

## Support

For issues or questions:
1. Check the test script output
2. Review server logs for error details
3. Verify database data integrity
4. Test with a simple claim first
