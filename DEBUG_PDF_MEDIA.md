# PDF Media Debug Guide

## समस्या: PDF में Images और Recordings नहीं दिख रहे

## Debug Steps

### Step 1: Database में Data Check करें

```bash
# Check क्या data database में है
python debug_claim_data.py CLAIM001
```

**Output कैसा होना चाहिए:**
```
✅ Claim found: CLAIM001 (ID: 1)

📸 Images: 2 found
  1. ID: 1, Type: doctor_selfie, Format: png
  2. ID: 2, Type: patient_image, Format: jpg

🎥 S3 Recordings: 1 found
  1. ID: 1, S3 Key: recordings/claim_1/video.webm

🎬 Meeting Videos: 1 found
  1. ID: 1, Format: webm
```

**अगर "0 found" दिख रहा है तो:**
- ⚠️ Database में data नहीं है!
- पहले media upload करना होगा

### Step 2: Backend Logs Check करें

```bash
# Backend start करें (logs दिखेंगे)
cd backend
uvicorn app.main:app --reload --port 5000
```

### Step 3: PDF Generate करें और Logs देखें

```bash
# नई terminal में
curl -X GET "http://localhost:5000/api/pdf/claim/CLAIM001/report" \
  --output test_report.pdf
```

**Backend में ये logs दिखने चाहिए:**
```
DEBUG: Adding 2 images to PDF
DEBUG: S3 Recordings: 1, Meeting Videos: 1, Total: 2
DEBUG: Adding 2 recordings to PDF
```

**अगर ये दिख रहा है:**
```
DEBUG: No images found for this claim
DEBUG: No recordings found for this claim
```
➡️ तो database में data नहीं है!

## Solutions

### Solution 1: अगर Database में Data नहीं है

**पहले Media Upload करें:**

```bash
# 1. Check WebRTC endpoints
curl http://localhost:5000/api/webrtc/claims/1/media

# 2. अगर empty है, तो media upload करें
# Images upload करने के लिए WebRTC endpoint use करें
# या frontend से capture करें
```

### Solution 2: Claim ID vs Claim Number Issue

```python
# Check करें कि claim_id सही है
python debug_claim_data.py CLAIM001
```

**Important:**
- PDF endpoint `claim_number` use करता है (string: "CLAIM001")
- WebRTC endpoints `claim_id` use करती हैं (integer: 1)

### Solution 3: Data Upload करें (Test के लिए)

```bash
# Test images और recordings upload करने के लिए
# WebRTC API use करें

# Example: Image upload
curl -X POST "http://localhost:5000/api/webrtc/images/capture-dual" \
  -H "Content-Type: application/json" \
  -d '{
    "meeting_id": "test-meeting-1",
    "claim_id": 1,
    "doctor_image_data": "data:image/png;base64,...",
    "patient_image_data": "data:image/png;base64,...",
    "image_format": "png"
  }'
```

## Quick Verification

### Test पूरा Flow:

```bash
# 1. Database check
python debug_claim_data.py CLAIM001

# 2. PDF generate
python test_pdf_urls.py CLAIM001

# 3. PDF open करें
open claim_report_CLAIM001_with_urls.pdf
```

## Common Issues

### Issue 1: "No images found"
**Cause:** Database में images नहीं हैं  
**Solution:** WebRTC dual capture API से images upload करें

### Issue 2: "No recordings found"
**Cause:** Database में recordings नहीं हैं  
**Solution:** Video recording save करें via WebRTC API

### Issue 3: Wrong claim_id
**Cause:** claim_number और claim_id match नहीं कर रहे  
**Solution:** 
```bash
# Correct claim_id find करें
python debug_claim_data.py CLAIM001
# Output में claim_id देखें
```

### Issue 4: Database connection error
**Cause:** Database running नहीं है  
**Solution:**
```bash
# PostgreSQL start करें
# macOS:
brew services start postgresql

# या Docker:
docker-compose up -d db
```

## Expected PDF Structure

✅ **अगर Data है तो PDF में होना चाहिए:**

```
Page 1: Claim Information
Page 2: Patient & Medical Details  
Page 3: Location with Map
Page 4: Images Table
  ┌────┬──────────┬────────┬──────────────────────┐
  │ #  │ Type     │ Format │ Download URL         │
  ├────┼──────────┼────────┼──────────────────────┤
  │ 1  │ Doctor   │ PNG    │ http://localhost:... │
  │ 2  │ Patient  │ JPG    │ http://localhost:... │
  └────┴──────────┴────────┴──────────────────────┘

Page 5: Recordings Table
  ┌────┬────────┬────────┬──────────────────────┐
  │ #  │ Type   │ Format │ Download URL         │
  ├────┼────────┼────────┼──────────────────────┤
  │ 1  │ Screen │ WEBM   │ http://localhost:... │
  └────┴────────┴────────┴──────────────────────┘

Page 6: Meeting Information
```

## Troubleshooting Checklist

- [ ] Database में claim exist करता है?
  ```bash
  python debug_claim_data.py CLAIM001
  ```

- [ ] Images database में हैं?
  ```bash
  # Check करें: "📸 Images: X found"
  ```

- [ ] Recordings database में हैं?
  ```bash
  # Check करें: "🎥 Recordings: X found"
  ```

- [ ] Backend running है?
  ```bash
  curl http://localhost:5000/api/pdf/health
  ```

- [ ] claim_id सही है?
  ```bash
  # debug_claim_data.py output में check करें
  ```

- [ ] Backend logs में क्या दिख रहा है?
  ```bash
  # Terminal में backend logs देखें
  # "DEBUG: Adding X images" दिखना चाहिए
  ```

## Next Steps

1. **अगर database में data नहीं है:**
   - Frontend से video call करें
   - Images capture करें
   - Videos record करें
   - Location save करें

2. **अगर data है लेकिन PDF में नहीं दिख रहा:**
   - Backend logs check करें
   - Error messages देखें
   - Issue report करें

3. **अगर सब कुछ ठीक है:**
   - PDF successfully generate होगा
   - Images और recordings sections दिखेंगे
   - Download URLs clickable होंगे

## Support Commands

```bash
# Full debug
python debug_claim_data.py CLAIM001

# Generate PDF with logs
python test_pdf_urls.py CLAIM001

# Check WebRTC media
curl http://localhost:5000/api/webrtc/claims/1/media | json_pp

# Health check
curl http://localhost:5000/api/pdf/health
```

---

**अगर अभी भी problem है:**
1. Backend logs screenshot लें
2. `debug_claim_data.py` output screenshot लें  
3. Error messages share करें
