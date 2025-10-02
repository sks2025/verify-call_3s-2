# PDF Claim ID Debug Fix

## समस्या (Problem)
PDF generation में claim_id API को properly नहीं mil रही थी।

## किया गया Fix (Solution Applied)

### 1. Debug Logging Added
**File: `backend/app/services/pdf_generator.py`**

#### Function: `fetch_claim_data_from_db()`
Added debug logs to track:
- Claim number being searched
- Whether claim is found in database
- Claim ID being used for WebRTC API call

```python
print(f"DEBUG: Fetching claim data for claim_number: {claim_number}")
print(f"DEBUG: Found claim with ID: {claim.id}, claim_number: {claim.claim_number}")
print(f"DEBUG: About to fetch WebRTC media with claim_id: {claim.id}")
```

#### Function: `fetch_webrtc_media_data()`
Added debug logs to track:
- WebRTC URL being called
- Claim ID and its type
- API response status and data
- Detailed error information with traceback

```python
print(f"DEBUG: Fetching WebRTC media from URL: {webrtc_url}")
print(f"DEBUG: Claim ID being used: {claim_id}, Type: {type(claim_id)}")
print(f"DEBUG: WebRTC API Response Status: {response.status_code}")
print(f"DEBUG: WebRTC API Response Data: {data}")
```

### 2. Error Handling Improved
- Added detailed exception logging with traceback
- Added exception type logging
- Better error messages for debugging

### 3. Test Script Created
**File: `test_pdf_debug.py`**

Features:
- ✅ Tests PDF endpoint
- ✅ Tests WebRTC media endpoint
- ✅ Checks if claim exists
- ✅ Shows detailed response information
- ✅ Saves generated PDF

## कैसे Use करें (How to Use)

### Step 1: Backend Server को Start करें
```bash
cd backend
python -m uvicorn app.main:app --reload --port 5000
```

### Step 2: Test Script Run करें
```bash
# Default claim number (123456654321) के साथ
python test_pdf_debug.py

# या किसी specific claim number के साथ
python test_pdf_debug.py YOUR_CLAIM_NUMBER
```

### Step 3: Backend Logs देखें
Backend terminal में ये debug messages दिखेंगे:
```
DEBUG: Fetching claim data for claim_number: 123456654321
DEBUG: Found claim with ID: 123, claim_number: 123456654321
DEBUG: About to fetch WebRTC media with claim_id: 123
DEBUG: Fetching WebRTC media from URL: http://localhost:5000/api/webrtc/claims/123/media
DEBUG: Claim ID being used: 123, Type: <class 'int'>
DEBUG: WebRTC API Response Status: 200
DEBUG: WebRTC API Response Data: {...}
```

## API Endpoints

### PDF Generation
```
GET http://localhost:5000/api/claims/{claim_number}/pdf
```

**Flow:**
1. Claim number से claim find करता है
2. Claim ka ID निकालता है
3. WebRTC API से media data fetch करता है
4. PDF generate करता है

### WebRTC Media
```
GET http://localhost:5000/api/webrtc/claims/{claim_id}/media
```

**Returns:**
- Images list
- Recordings list
- Location data
- Total counts

## Common Issues & Solutions

### Issue 1: Claim Not Found (404)
**Solution:**
- Check करें claim database में exist करता है या नहीं
- Test script automatically check करता है

### Issue 2: WebRTC API Failed
**Possible Reasons:**
- WebRTC endpoint not responding
- Wrong claim_id
- Database connection issue

**Debug:**
```bash
# Direct WebRTC test
curl http://localhost:5000/api/webrtc/claims/123/media
```

### Issue 3: Timeout
**Solution:**
- Backend server running check करें
- Database connection check करें
- Network issues check करें

## Testing Examples

### Test with curl
```bash
# Test PDF generation
curl -o test.pdf http://localhost:5000/api/claims/123456654321/pdf

# Test WebRTC media endpoint (first get claim ID)
curl http://localhost:5000/api/webrtc/claims/123/media
```

### Test with Python script
```bash
# Full debug test
python test_pdf_debug.py 123456654321
```

## Debug Output Example

```
🔍 PDF Generation Debug Tool
Testing with claim_number: 123456654321

============================================================
Checking if Claim Exists: 123456654321
============================================================

📍 Making request to: http://localhost:5000/api/claims/123456654321

✅ Claim Found!
   Claim ID: 123
   Claim Number: 123456654321

============================================================
Testing WebRTC Media Endpoint for Claim ID: 123
============================================================

📍 Making request to: http://localhost:5000/api/webrtc/claims/123/media

✅ Response Status Code: 200

📦 Media Data Received:
   Images: 5
   Recordings: 2
   Has Location: True

============================================================
Testing PDF Generation for Claim: 123456654321
============================================================

📍 Making request to: http://localhost:5000/api/claims/123456654321/pdf

✅ Response Status Code: 200
✅ SUCCESS! PDF saved as: test_claim_123456654321.pdf
📊 PDF Size: 45678 bytes
```

## Files Modified

1. ✅ `backend/app/services/pdf_generator.py`
   - Added debug logging in `fetch_claim_data_from_db()`
   - Added debug logging in `fetch_webrtc_media_data()`
   - Improved error handling

2. ✅ `test_pdf_debug.py` (New)
   - Complete debug test script
   - Tests all endpoints
   - Shows detailed information

## Next Steps

1. Run the test script: `python test_pdf_debug.py`
2. Check backend logs for DEBUG messages
3. If issue persists, share the debug output
4. Verify claim exists in database
5. Verify WebRTC endpoint is working

---

## महत्वपूर्ण Notes (Important Notes)

- ⚠️ Claim number aur Claim ID alag hain
- ⚠️ PDF endpoint claim_number use karta hai (string)
- ⚠️ WebRTC endpoint claim_id use karta hai (integer)
- ⚠️ Automatically conversion hota hai code mein

---

**Debug logs backend terminal mein dikhengi, test script terminal mein nahi!**
