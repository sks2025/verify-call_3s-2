# PDF Table Format Update - Images & Location Display

## Overview
Updated the PDF generation to display all media files in a comprehensive table format with download links, location information, AND actual image previews with location details.

## What Changed

### 1. **All Media Files in Single Table** 
The PDF now shows all media files (recordings, images, etc.) in one consolidated table with the following columns:
- **Type**: Shows the media type (Recording, Image, etc.) with ID
- **File Name**: The actual filename
- **Details**: Important metadata (duration, file type, size, capture time, **LOCATION**)
- **Download Link**: Clickable download links for each file
- **Location**: Patient location address displayed for each media item

### 2. **Image Previews with Location (NEW!)**
Added a dedicated section showing actual image previews with location information:
- Each image is displayed at 4" x 3" size
- Image details table includes location
- Location caption shown below each image
- Automatic page break for better organization

### 3. **Detailed Location Information Table**
A separate comprehensive location table showing:
- **Person** (Patient/Doctor)
- **Coordinates** (Latitude, Longitude)
- **Address**
- **Timestamp**
- **Accuracy**

Additionally includes:
- Distance between patient and doctor (if available)
- Google Maps image showing patient location

## Features

### Media Table Features:
- ✅ All recordings with download links
- ✅ All images with download links  
- ✅ File details (size, duration, type, **location**)
- ✅ Location information for each media item in table
- ✅ Location shown in Details column as well
- ✅ Professional table styling with alternating row colors
- ✅ Clickable download links in blue color

### Image Preview Features (NEW!):
- ✅ Full-size image previews (4" x 3")
- ✅ Each image shows with its details table
- ✅ Location displayed in table AND below image
- ✅ Image ID, filename, type, user, capture time
- ✅ Clickable download links for each image
- ✅ Automatic page break for clean layout
- ✅ Error handling if image can't be loaded

### Location Table Features:
- ✅ Patient and doctor coordinates
- ✅ Full address information
- ✅ Location accuracy
- ✅ Timestamp of location capture
- ✅ Distance calculation between patient and doctor
- ✅ Google Maps static image of patient location

## How to Use

### Generate PDF for a Claim:
```bash
# Using claim number
GET /api/claims/{claim_number}/pdf

# Example:
curl http://localhost:5000/api/claims/CLM123456/pdf --output claim_report.pdf
```

### Parameters:
- `include_images`: Include images in PDF (default: true)
- `include_maps`: Include Google Maps images (default: true)

## Table Structure

### All Media Files Table:
| Type | File Name | Details | Download Link | Location |
|------|-----------|---------|---------------|----------|
| Recording<br/>ID: 123 | video.webm | Duration: 120s<br/>Type: video/webm<br/>Size: 2048000 bytes | [Download] | 123 Main St, City |
| Image<br/>ID: 456 | photo.jpg | Type: profile<br/>User: John Doe<br/>Captured: 2024-01-15 | [Download] | 123 Main St, City |

### Location Information Table:
| Person | Coordinates | Address | Timestamp | Accuracy |
|--------|-------------|---------|-----------|----------|
| Patient | Lat: 28.5, Lng: 77.2 | 123 Main St, City | 2024-01-15 10:30 | 10m |
| Doctor | Lat: 28.6, Lng: 77.3 | 456 Hospital Rd | 2024-01-15 10:32 | NA |

## Benefits

1. **Better Organization**: All media in one place with consistent formatting
2. **Easy Downloads**: Direct download links for all files
3. **Location Context**: Location shown with each media item
4. **Professional Look**: Clean table design with proper styling
5. **Complete Information**: All important metadata visible at a glance

## Files Modified

- `/backend/app/services/pdf_generator.py`: Updated to create table-based layout with download links and location information

## Technical Details

### Table Styling:
- Header background: #2c5f88 (dark blue)
- Header text: White
- Row backgrounds: Alternating white and #f8f9fa (light gray)
- Download links: Blue (#007bff) with underline
- Grid lines: Gray borders for clarity

### Column Widths (Media Table):
- Type: 1.2 inches
- File Name: 1.8 inches
- Details: 2 inches
- Download Link: 1.5 inches
- Location: 1.5 inches

### Column Widths (Location Table):
- Person: 1 inch
- Coordinates: 2 inches
- Address: 2.5 inches
- Timestamp: 1.5 inches
- Accuracy: 1 inch

## Testing

To test the updated PDF format:

1. Generate a claim with media files
2. Access the PDF endpoint: `/api/claims/{claim_number}/pdf`
3. Check the PDF for:
   - All media files in table format
   - Download links are present and clickable
   - Location information displayed correctly
   - Table formatting is clean and professional

## Notes

- Download links are clickable in PDF viewers that support hyperlinks
- Location information is pulled from the claim's location data
- If no location is available, "NA" is displayed
- Google Maps integration requires GOOGLE_MAPS_API_KEY environment variable
