# PDF में Images और Videos Download URLs कैसे दिखाएं

## 🎯 समस्या
PDF में images और videos के download links नहीं दिख रहे

## ✅ Solution Implementation Complete!

मैंने PDF generator को update कर दिया है। अब ये होगा:

### 📄 PDF में क्या दिखेगा:

```
┌─────────────────────────────────────────────────────────────────┐
│                     IMAGES TABLE                                │
├────┬──────────────┬────────┬─────────┬──────────────────────────┤
│ #  │ Type         │ Format │ Size    │ Download URL             │
├────┼──────────────┼────────┼─────────┼──────────────────────────┤
│ 1  │ Doctor       │ PNG    │ 150 KB  │ http://localhost:5000... │
│ 2  │ Patient      │ JPG    │ 200 KB  │ http://localhost:5000... │
└────┴──────────────┴────────┴─────────┴──────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                  VIDEO RECORDINGS TABLE                         │
├────┬──────────────┬────────┬──────────┬─────────────────────────┤
│ #  │ Type         │ Format │ Duration │ Download URL            │
├────┼──────────────┼────────┼──────────┼─────────────────────────┤
│ 1  │ Screen       │ WEBM   │ 120s     │ http://localhost:5000...│
│ 2  │ Camera       │ MP4    │ 60s      │ http://localhost:5000...│
└────┴──────────────┴────────┴──────────┴─────────────────────────┘
```

### 🔧 Code Changes Done:

**File: `backend/app/services/pdf_generator.py`**

#### Images Section (Lines 389-436):
```python
# Images Section
if images:
    print(f"DEBUG: Adding {len(images)} images to PDF")
    story.append(PageBreak())
    story.append(Paragraph(f"Images ({len(images)} total)", heading_style))
    
    image_data = [["#", "Type", "Format", "Size (KB)", "Captured At", "Download URL"]]
    
    for idx, img in enumerate(images, 1):
        download_url = f"{base_url}/api/webrtc/images/{img.id}/download"
        
        # Create clickable URL with visible text
        url_text = f'<link href="{download_url}" color="blue"><u>{download_url}</u></link>'
        
        image_data.append([
            str(idx),
            img.image_type or "N/A",
            img.image_format or "N/A",
            file_size_kb,
            captured_at,
            Paragraph(url_text, ParagraphStyle('URLStyle', parent=normal_style, fontSize=7, leading=9))
        ])
    
    # Table with proper widths for URLs
    image_table = Table(image_data, colWidths=[0.3*inch, 1*inch, 0.7*inch, 0.8*inch, 1.2*inch, 3*inch])
```

#### Recordings Section (Lines 438-496):
```python
# Recordings Section
if all_recordings:
    print(f"DEBUG: Adding {len(all_recordings)} recordings to PDF")
    story.append(PageBreak())
    story.append(Paragraph(f"Video Recordings ({len(all_recordings)} total)", heading_style))
    
    recording_data = [["#", "Type", "Format", "Duration", "Size (MB)", "Download URL"]]
    
    for idx, rec in enumerate(all_recordings, 1):
        # Create download URL based on type
        if hasattr(rec, 'duration_sec'):  # S3 Recording
            download_url = rec.s3_url if rec.s3_url else f"{base_url}/api/webrtc/recordings/{rec.id}/download"
        else:  # Meeting Video
            download_url = f"{base_url}/api/webrtc/recordings/{rec.id}/download"
        
        # Create clickable URL with visible text
        url_text = f'<link href="{download_url}" color="blue"><u>{download_url}</u></link>'
        
        recording_data.append([
            str(idx),
            rec_type,
            rec_format,
            duration,
            file_size_mb,
            Paragraph(url_text, ParagraphStyle('RecURLStyle', parent=normal_style, fontSize=7, leading=9))
        ])
    
    # Table with proper widths for URLs
    recording_table = Table(recording_data, colWidths=[0.3*inch, 1.2*inch, 0.8*inch, 0.8*inch, 0.9*inch, 3*inch])
```

## 🚀 Testing Steps:

### Step 1: Backend Start करें

```bash
cd backend

# Virtual environment activate करें (if using)
source venv/bin/activate  # Linux/Mac
# OR
venv\Scripts\activate  # Windows

# Backend start करें
uvicorn app.main:app --reload --port 5000
```

### Step 2: PDF Generate करें

```bash
# नई terminal में
curl -X GET "http://localhost:5000/api/pdf/claim/CLAIM001/report" \
  --output claim_report.pdf
```

### Step 3: Backend Logs Check करें

Backend terminal में ये दिखेगा:
```
DEBUG: Adding 2 images to PDF
DEBUG: S3 Recordings: 1, Meeting Videos: 1, Total: 2
DEBUG: Adding 2 recordings to PDF
```

**अगर ये दिखे:**
```
DEBUG: No images found for this claim
DEBUG: No recordings found for this claim
```

➡️ तो **database में data नहीं है!**

## ⚠️ Important: Database में Data होना चाहिए

### PDF में images/videos दिखने के लिए:

1. **Images upload होने चाहिए:**
   ```bash
   curl -X POST "http://localhost:5000/api/webrtc/images/capture-dual" \
     -H "Content-Type: application/json" \
     -d '{
       "meeting_id": "test-meeting",
       "claim_id": 1,
       "doctor_image_data": "data:image/png;base64,...",
       "patient_image_data": "data:image/png;base64,...",
       "image_format": "png"
     }'
   ```

2. **Videos save होने चाहिए:**
   ```bash
   curl -X POST "http://localhost:5000/api/webrtc/recordings/save" \
     -H "Content-Type: application/json" \
     -d '{
       "meeting_id": "test-meeting",
       "claim_id": 1,
       "user_id": "doctor_001",
       "user_name": "Dr. Smith",
       "video_data": "data:video/webm;base64,...",
       "video_format": "webm",
       "duration_seconds": 120,
       "recording_type": "screen"
     }'
   ```

## 📊 URL Format:

### Images Download URL:
```
http://localhost:5000/api/webrtc/images/{image_id}/download
```

### Videos Download URL:
```
http://localhost:5000/api/webrtc/recordings/{recording_id}/download
```

या S3 URL:
```
https://s3.amazonaws.com/bucket-name/recordings/video.webm
```

## ✨ Features:

1. **✅ Full URL Visible** - पूरा URL text में दिखता है
2. **✅ Clickable Links** - PDF में click करने पर download होगा
3. **✅ Blue Underlined** - URLs नीले रंग में underlined हैं
4. **✅ Copy-able** - Users URL को copy कर सकते हैं
5. **✅ Multiple Sources** - S3 और local files दोनों support

## 🔍 Debug Commands:

### Check if media exists:
```bash
# Via API
curl http://localhost:5000/api/webrtc/claims/1/media | json_pp

# Expected output:
{
  "claim_id": 1,
  "images": [
    {
      "id": 1,
      "image_type": "doctor_selfie",
      "download_url": "/api/webrtc/images/1/download"
    }
  ],
  "recordings": [
    {
      "id": 1,
      "recording_type": "screen",
      "download_url": "/api/webrtc/recordings/1/download"
    }
  ]
}
```

### Check backend logs:
```bash
# Backend terminal में देखें
# "DEBUG: Adding X images" दिखना चाहिए
```

## 💡 Quick Fix if No Data:

### Option 1: Use Frontend
1. Video call start करें
2. Images capture करें (doctor + patient)
3. Video record करें
4. Save करें
5. PDF generate करें

### Option 2: Direct API Calls
```bash
# 1. Create meeting
curl -X POST "http://localhost:5000/api/webrtc/meetings/create" \
  -H "Content-Type: application/json" \
  -d '{
    "meeting_name": "Test Meeting",
    "user_name": "Dr. Smith",
    "claim_id": 1
  }'

# 2. Upload images
curl -X POST "http://localhost:5000/api/webrtc/images/capture-dual" \
  -H "Content-Type: application/json" \
  -d @test_images.json

# 3. Generate PDF
curl -X GET "http://localhost:5000/api/pdf/claim/CLAIM001/report" \
  --output report.pdf
```

## 📝 Summary:

### ✅ What's Done:
- PDF generator updated
- URLs are now visible and clickable
- Debug logging added
- Proper table formatting
- Blue color for URLs
- Underline for clickability

### ⚠️ What You Need to Do:
1. **Backend start करें**
2. **Database में data upload करें** (images + videos)
3. **PDF generate करें**
4. **Check करें** - URLs दिखने चाहिए

### 🎯 Expected Result:
जब database में proper data होगा, तब PDF में:
- Images table with full download URLs
- Videos table with full download URLs
- URLs clickable और copy-able
- Google Maps location (if available)

---

**अगर अभी भी problem है:**
1. Backend logs screenshot लें
2. Database data check करें
3. Error message share करें
