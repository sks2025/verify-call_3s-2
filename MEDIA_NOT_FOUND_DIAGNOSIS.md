# Media Not Found - Diagnosis & Solution

## 🔍 Problem Analysis

### Current Situation
```
URL: http://localhost:5000/api/webrtc/claims/6/media
Response: 200 OK ✅
```

```json
{
  "claim_id": 6,
  "images": [],              ← EMPTY (Problem!)
  "recordings": [],          ← EMPTY (Problem!)
  "location": {...},         ← Available
  "total_images": 0,
  "total_recordings": 0,
  "has_location": true
}
```

### What's Working ✅
1. **Claim ID pass ho raha hai** - `claim_id: 6` sahi hai
2. **API respond kar raha hai** - 200 OK status
3. **Location data mil raha hai** - Location object present hai
4. **No errors** - Koi error nahi aa rahi

### What's NOT Working ❌
1. **Images empty hain** - `images: []`
2. **Recordings empty hain** - `recordings: []`
3. **Counts zero hain** - `total_images: 0, total_recordings: 0`

---

## 🎯 Root Cause

**Database mein claim_id 6 ke liye media data nahi hai!**

Ye 3 tables check hote hain:
1. `Images` table - Empty for claim_id 6
2. `Recording` table - Empty for claim_id 6
3. `MeetingVideo` table - Empty for claim_id 6

---

## 🔧 Diagnosis Tools

### Tool 1: Check Database (Python Script)
```bash
python check_media_in_db.py 6
```

**Ye script check karega:**
- ✅ Claim exist karta hai ya nahi
- ✅ Images table mein data hai ya nahi
- ✅ Recording table mein data hai ya nahi
- ✅ MeetingVideo table mein data hai ya nahi
- ✅ Total media count

**Expected Output:**
```
[1] Checking if claim exists...
✅ Claim found: ID=6, claim_number=123456654321

[2] Checking Images table...
❌ No images found for claim_id 6

[3] Checking Recording table (S3 recordings)...
❌ No recordings found in Recording table for claim_id 6

[4] Checking MeetingVideo table (local recordings)...
❌ No videos found in MeetingVideo table for claim_id 6

Summary:
  Images: 0
  Recordings (S3): 0
  Meeting Videos: 0
  Total Media: 0

⚠️  NO MEDIA FOUND!
```

### Tool 2: Test Media API (Shell Script)
```bash
./test_media_endpoint.sh 6
```

**Ye script test karega:**
- WebRTC media API response
- Total images aur recordings count
- Location data availability
- Formatted output

---

## 💡 Possible Reasons

### Why is media empty?

1. **No Video Call Made**
   - Claim 6 ke liye video call nahi hua
   - Solution: Video call karein aur images capture karein

2. **Images Not Captured**
   - Video call hua but images capture nahi kiye
   - Solution: Video call mein capture button use karein

3. **Recordings Not Saved**
   - Recording start nahi hui ya save nahi hui
   - Solution: Recording properly start karein

4. **Wrong Table/Query**
   - Data different table mein hai
   - Solution: All tables check karein

5. **Data Sync Issue**
   - Frontend se data backend tak nahi pahuncha
   - Solution: API logs check karein

---

## ✅ Solutions

### Solution 1: Verify Claim Has Media
```bash
# Check all claims with media
python check_media_in_db.py

# Then choose 'y' to see list
```

Ye dikhayega kaun se claims mein media hai.

### Solution 2: Make a Video Call
Agar claim 6 mein media nahi hai, to:

1. Video call start karein for claim 6
2. Images capture karein (capture button)
3. Recording start karein
4. Recording save karein
5. Phir se API test karein

### Solution 3: Test with Another Claim
Agar kisi aur claim mein media hai:

```bash
# Check which claims have media
python check_media_in_db.py

# Then test with that claim_id
./test_media_endpoint.sh <claim_id_with_media>
```

### Solution 4: Check Backend Logs
Backend terminal mein dekho kya errors aa rahe hain:

```bash
# In backend terminal, watch for:
- Image capture errors
- S3 upload errors
- Database insert errors
```

---

## 🧪 Testing Workflow

### Step 1: Check Current Claim
```bash
python check_media_in_db.py 6
```

### Step 2: Find Claims with Media
```bash
# Run script and choose 'y'
python check_media_in_db.py
```

Output example:
```
✅ Claim ID: 5, Number: 111222333
   Images: 3, Recordings: 1, Videos: 0

✅ Claim ID: 7, Number: 444555666
   Images: 5, Recordings: 2, Videos: 1
```

### Step 3: Test with Valid Claim
```bash
./test_media_endpoint.sh 5
```

### Step 4: Generate PDF
```bash
curl -o test.pdf http://localhost:5000/api/claims/111222333/pdf
```

---

## 📊 Expected vs Actual

### If Media EXISTS in Database:
**Request:**
```
GET /api/webrtc/claims/5/media
```

**Response:**
```json
{
  "claim_id": 5,
  "images": [
    {
      "id": 1,
      "filename": "image_1.jpg",
      "view_url": "http://...",
      "download_url": "/api/webrtc/images/1/download"
    }
  ],
  "recordings": [
    {
      "id": 1,
      "s3_url": "https://...",
      "duration_sec": 120
    }
  ],
  "total_images": 3,
  "total_recordings": 1,
  "has_location": true
}
```

### If Media DOESN'T EXIST:
**Request:**
```
GET /api/webrtc/claims/6/media
```

**Response:**
```json
{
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

## 🔍 Debug Checklist

- [ ] Claim exists in database? → `python check_media_in_db.py 6`
- [ ] Images in Images table? → Check script output
- [ ] Recordings in Recording table? → Check script output
- [ ] Videos in MeetingVideo table? → Check script output
- [ ] WebRTC API responding? → `./test_media_endpoint.sh 6`
- [ ] Location data present? → Should show in response
- [ ] Other claims have media? → Run `python check_media_in_db.py` and check
- [ ] Video call was made? → Check with frontend
- [ ] Images were captured? → Check capture button was clicked
- [ ] Recordings were saved? → Check save recording functionality

---

## 🎯 Quick Commands

```bash
# Check database for claim 6
python check_media_in_db.py 6

# Test API for claim 6
./test_media_endpoint.sh 6

# Find all claims with media
python check_media_in_db.py
# (then choose 'y')

# Test with different claim_id
./test_media_endpoint.sh <claim_id>

# Generate PDF
curl -o test.pdf http://localhost:5000/api/claims/<claim_number>/pdf
```

---

## 📝 Summary

### Problem
- API sahi kaam kar raha hai ✅
- Claim ID sahi pass ho raha hai ✅
- But **database mein media nahi hai** ❌

### Solution
1. Check karein database mein media hai ya nahi → `python check_media_in_db.py 6`
2. Agar nahi hai, to video call karke media capture karein
3. Ya kisi aur claim ko use karein jismein media ho
4. Test karein → `./test_media_endpoint.sh <claim_id>`

### Key Point
**API code sahi hai, data database mein nahi hai!** 🎯

---

## 🚀 Next Steps

1. Run: `python check_media_in_db.py 6`
2. Dekho output kya aata hai
3. Agar media nahi hai:
   - Option A: Video call karein aur media capture karein
   - Option B: Kisi aur claim ko use karein jo media ke saath ho
4. Test karein: `./test_media_endpoint.sh <claim_id>`
5. PDF generate karein: `curl -o test.pdf http://localhost:5000/api/claims/<claim_number>/pdf`
