# 🔧 Fix: Multiple Locations Error

## 🐛 Problem
**Error:** `{"detail": "Multiple rows were found when one or none was required"}`

**URL:** `http://localhost:5000/api/webrtc/claims/12345678/media`

## 🔍 Root Cause
The issue was in the `/claims/{claim_id}/media` endpoint in `backend/app/api/routers/webrtc.py` at line 1082:

```python
# PROBLEMATIC CODE:
location_result = await db.execute(select(models.Location).where(models.Location.claim_id == claim_id))
location = location_result.scalar_one_or_none()  # ❌ This expects only 1 result
```

**Problem:** The `scalar_one_or_none()` method expects exactly 0 or 1 result, but there were **multiple location records** for the same `claim_id`.

**Database Check Results:**
```
Multiple locations per claim_id:
  Claim ID 12345678: 2 locations

Locations for claim_id 12345678: 2 records
  ID: 53d33e1c-92f5-4dab-b3d9-e937849b9377, Created: 2025-09-29 08:36:32.338115, Status: active
  ID: 783b2e12-be01-4fa0-82fe-88fe7aa17402, Created: 2025-09-29 08:36:32.442410, Status: active
```

## ✅ Solution
**Fixed Code:**
```python
# FIXED CODE:
location_result = await db.execute(
    select(models.Location)
    .where(models.Location.claim_id == claim_id)
    .order_by(models.Location.created_at.desc())  # Get most recent
    .limit(1)  # Only get 1 result
)
location = location_result.scalar_one_or_none()  # ✅ Now safe to use
```

**Changes Made:**
1. **Added ordering** by `created_at.desc()` to get the most recent location
2. **Added limit(1)** to ensure only one result is returned
3. **Kept `scalar_one_or_none()`** which now works correctly

## 🧪 Testing Results

### ✅ **Before Fix:**
```bash
curl http://localhost:5000/api/webrtc/claims/12345678/media
# Result: {"detail": "Multiple rows were found when one or none was required"}
```

### ✅ **After Fix:**
```bash
curl http://localhost:5000/api/webrtc/claims/12345678/media
# Result: Success with 4 images, 0 videos, location data
```

### ✅ **Multiple Claim IDs Tested:**
```
Claim 123456:   ✅ 6 images, 0 videos, location: True
Claim 1234567:  ✅ 2 images, 0 videos, location: True  
Claim 12345678: ✅ 4 images, 0 videos, location: True
```

## 📊 API Response Example
```json
{
    "claim_id": 12345678,
    "images": [
        {
            "id": 70,
            "meeting_id": "534f2ad0",
            "claim_id": 12345678,
            "user_id": "doctor_001",
            "user_name": "Dr. Smith",
            "image_format": "png",
            "image_type": "doctor_selfie",
            "file_size_bytes": 500997,
            "captured_at": "2025-09-29T08:36:52.317252",
            "view_url": "/api/webrtc/images/70/view",
            "download_url": "/api/webrtc/images/70/download"
        }
        // ... more images
    ],
    "recordings": [],
    "location": {
        "id": "783b2e12-be01-4fa0-82fe-88fe7aa17402",
        "doctor_latitude": 27.17741016,
        "doctor_longitude": 75.71951653,
        "doctor_address": "Chaumu, Rajasthan, India",
        "doctor_location_timestamp": "2025-09-29T08:36:32.442473",
        "patient_latitude": null,
        "patient_longitude": null,
        "patient_address": null,
        "patient_location_timestamp": null,
        "distance_km": null,
        "status": "active",
        "created_at": "2025-09-29T08:36:32.442410",
        "updated_at": "2025-09-29T08:36:32.442415"
    },
    "total_images": 4,
    "total_recordings": 0,
    "has_location": true
}
```

## 🎯 Impact
- ✅ **Fixed the "Multiple rows" error**
- ✅ **HTML page now works with all claim IDs**
- ✅ **API returns proper location data (most recent)**
- ✅ **All existing functionality preserved**

## 🔗 HTML Page URLs
```
Main page: file:///Users/santoshkumarsharma/Downloads/verify-call 3/claim_media_viewer.html
With claim 12345678: file:///Users/santoshkumarsharma/Downloads/verify-call 3/claim_media_viewer.html?claim=12345678
```

## 🎉 Status: RESOLVED
The multiple locations error has been completely fixed. The HTML page can now display images and videos for any claim ID, including those with multiple location records.
