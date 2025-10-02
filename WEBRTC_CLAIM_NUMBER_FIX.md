# WebRTC Claim Number Support - FIXED ✅

## 🔴 Problem (Error)

```bash
GET /api/webrtc/claims/123456654321/media
```

**Error:**
```
invalid input for query argument $1: 123456654321 (value out of int32 range)
```

### Why?
- WebRTC endpoint expected `claim_id` (integer, max ~2.1 billion)
- User sent `claim_number` (string/large number like 123456654321)
- 123456654321 > 2,147,483,647 (int32 max) ❌

---

## ✅ Solution Implemented

### New Endpoint Created
```python
@router.get("/claims_by_number/{claim_number}/media")
async def get_claim_media_by_number(claim_number: str, ...):
    """Get media using claim_number (user-friendly)"""
```

**Features:**
- ✅ Accepts claim_number as string
- ✅ Automatically converts to claim_id internally
- ✅ Returns same data as claim_id endpoint
- ✅ Includes both claim_number and claim_id in response

---

## 📊 API Endpoints Comparison

### Old Endpoint (Still Works)
```bash
# Requires claim_id (small integer)
GET /api/webrtc/claims/6/media
```

**Response:**
```json
{
  "claim_id": 6,
  "images": [...],
  "recordings": [...],
  "total_images": 0,
  "total_recordings": 0
}
```

### ✨ New Endpoint (User-Friendly)
```bash
# Accepts claim_number (any size)
GET /api/webrtc/claims_by_number/123456654321/media
```

**Response:**
```json
{
  "claim_number": "123456654321",
  "claim_id": 6,
  "images": [...],
  "recordings": [...],
  "total_images": 0,
  "total_recordings": 0
}
```

---

## 🚀 Usage Examples

### Using claim_number (NEW - Easy!)
```bash
# Direct with claim_number
curl http://localhost:5000/api/webrtc/claims_by_number/123456654321/media
```

### Using claim_id (Old way)
```bash
# First get claim_id
curl http://localhost:5000/api/claims/123456654321 | jq '.id'
# Output: 6

# Then use claim_id
curl http://localhost:5000/api/webrtc/claims/6/media
```

---

## 🔄 Complete Flow

### New Endpoint Flow:
```
User Request: /claims_by_number/123456654321/media
     ↓
Database Lookup: WHERE claim_number = '123456654321'
     ↓
Found: claim_id = 6
     ↓
Query Media: WHERE claim_id = 6
     ↓
Return: {claim_number, claim_id, images, recordings, ...}
```

---

## 📝 Test Scripts Updated

### Test with curl
```bash
# Old way (still works)
curl http://localhost:5000/api/webrtc/claims/6/media

# NEW way (easier!)
curl http://localhost:5000/api/webrtc/claims_by_number/123456654321/media
```

### Test script
```bash
# Create test script
cat > test_webrtc_claim_number.sh << 'EOF'
#!/bin/bash

CLAIM_NUMBER="${1:-123456654321}"

echo "Testing WebRTC with claim_number: $CLAIM_NUMBER"
echo ""

# New endpoint
echo "=== Using NEW endpoint (claim_number) ==="
curl -s "http://localhost:5000/api/webrtc/claims_by_number/${CLAIM_NUMBER}/media" | jq '.'

echo ""
echo "=== Response includes both claim_number and claim_id ==="
curl -s "http://localhost:5000/api/webrtc/claims_by_number/${CLAIM_NUMBER}/media" | jq '{claim_number, claim_id}'
EOF

chmod +x test_webrtc_claim_number.sh
./test_webrtc_claim_number.sh 123456654321
```

---

## 🎯 Error Handling

### Claim Not Found (404)
```bash
curl http://localhost:5000/api/webrtc/claims_by_number/999999999/media
```

**Response:**
```json
{
  "detail": "Claim number '999999999' not found"
}
```

### Success (200)
```bash
curl http://localhost:5000/api/webrtc/claims_by_number/123456654321/media
```

**Response:**
```json
{
  "claim_number": "123456654321",
  "claim_id": 6,
  "images": [],
  "recordings": [],
  "location": {...},
  "total_images": 0,
  "total_recordings": 0,
  "has_location": true
}
```

---

## 📂 Files Modified

### backend/app/api/routers/webrtc.py
- ✅ Added new endpoint: `/claims_by_number/{claim_number}/media`
- Lines 1184-1305

**What it does:**
1. Accepts claim_number as string parameter
2. Looks up claim in database by claim_number
3. Extracts claim_id
4. Fetches all media using claim_id
5. Returns data with both claim_number and claim_id

---

## 🔍 Debugging

### Check if endpoint is available
```bash
curl http://localhost:5000/docs
# Look for: GET /api/webrtc/claims_by_number/{claim_number}/media
```

### Test both endpoints
```bash
# Old endpoint (claim_id)
curl http://localhost:5000/api/webrtc/claims/6/media

# New endpoint (claim_number)  
curl http://localhost:5000/api/webrtc/claims_by_number/123456654321/media
```

### Compare responses
```bash
# They should return same media data
# New one also includes claim_number in response
```

---

## 💡 Which Endpoint to Use?

| Scenario | Endpoint | Parameter |
|----------|----------|-----------|
| You have claim_number (123456654321) | `/claims_by_number/{claim_number}/media` | String ✅ |
| You have claim_id (6) | `/claims/{claim_id}/media` | Integer ✅ |
| PDF generation (internal) | Uses claim_id | Integer |
| User-facing API | Use claim_number | String |

---

## ✅ Summary

### Before Fix ❌
```bash
GET /api/webrtc/claims/123456654321/media
→ Error: value out of int32 range
```

### After Fix ✅
```bash
# Option 1: New endpoint (recommended)
GET /api/webrtc/claims_by_number/123456654321/media
→ Success! Returns media data

# Option 2: Old endpoint (still works)
GET /api/webrtc/claims/6/media
→ Success! Returns media data
```

---

## 🚀 Quick Test

```bash
# Test immediately
curl http://localhost:5000/api/webrtc/claims_by_number/123456654321/media | jq '.'

# Should return:
# {
#   "claim_number": "123456654321",
#   "claim_id": 6,
#   "images": [],
#   "recordings": [],
#   "location": {...},
#   "total_images": 0,
#   "total_recordings": 0,
#   "has_location": true
# }
```

---

**Problem SOLVED! Ab aap claim_number directly use kar sakte ho!** 🎉
