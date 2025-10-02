# 🎥 Video Access URLs - Complete Guide

## 🎯 Overview

This document explains all the different ways to access videos and their complete URLs.

---

## 🔗 Video Access Methods

### 1. **API Endpoint URLs (Recommended)**

#### **View Video (Stream):**
```
http://localhost:5000/api/webrtc/recordings/{recording_id}/view
```

#### **Download Video:**
```
http://localhost:5000/api/webrtc/recordings/{recording_id}/download
```

#### **Example URLs:**
```
View: http://localhost:5000/api/webrtc/recordings/17/view
Download: http://localhost:5000/api/webrtc/recordings/17/download
```

### 2. **Direct File Access URLs**

#### **From Database view_url Field:**
```
http://localhost:5000/uploads/{view_url_from_database}
```

#### **Example:**
```
Database view_url: "recordings/claim_123456/recording_123456_doctor_001_20250929_133305_abc12345.webm"
Full URL: http://localhost:5000/uploads/recordings/claim_123456/recording_123456_doctor_001_20250929_133305_abc12345.webm
```

### 3. **Static File Serving (If Configured)**

#### **Direct File Access:**
```
http://localhost:5000/static/uploads/{file_path}
```

---

## 📋 Complete URL Examples

### **For Recording ID 17:**
```json
{
  "recording_id": 17,
  "view_url": "http://localhost:5000/api/webrtc/recordings/17/view",
  "download_url": "http://localhost:5000/api/webrtc/recordings/17/download",
  "file_path": "recordings/claim_123456/recording_123456_user_1qhmzk3j66u_20250929_133421_3c5ecd3e.webm",
  "direct_file_url": "http://localhost:5000/uploads/recordings/claim_123456/recording_123456_user_1qhmzk3j66u_20250929_133421_3c5ecd3e.webm"
}
```

### **For Recording ID 15:**
```json
{
  "recording_id": 15,
  "view_url": "http://localhost:5000/api/webrtc/recordings/15/view",
  "download_url": "http://localhost:5000/api/webrtc/recordings/15/download",
  "file_path": "recordings/claim_123456/recording_123456_user_hjbpnk4pjuu_20250929_133305_abc12345.webm",
  "direct_file_url": "http://localhost:5000/uploads/recordings/claim_123456/recording_123456_user_hjbpnk4pjuu_20250929_133305_abc12345.webm"
}
```

---

## 🛠️ How to Get Video URLs

### **Method 1: Get from API Response**

#### **Step 1: Get Recording Info**
```bash
curl -X GET "http://localhost:5000/api/webrtc/recordings/17"
```

#### **Step 2: Extract URLs from Response**
```json
{
  "id": 17,
  "view_url": "/api/webrtc/recordings/17/view",
  "download_url": "/api/webrtc/recordings/17/download",
  "file_path": "recordings/claim_123456/recording_123456_user_1qhmzk3j66u_20250929_133421_3c5ecd3e.webm"
}
```

#### **Step 3: Construct Full URLs**
```
Full View URL: http://localhost:5000/api/webrtc/recordings/17/view
Full Download URL: http://localhost:5000/api/webrtc/recordings/17/download
Direct File URL: http://localhost:5000/uploads/recordings/claim_123456/recording_123456_user_1qhmzk3j66u_20250929_133421_3c5ecd3e.webm
```

### **Method 2: Get from Claim Media**

#### **Get All Media for Claim:**
```bash
curl -X GET "http://localhost:5000/api/webrtc/claims/123456/media"
```

#### **Response Contains All URLs:**
```json
{
  "claim_id": 123456,
  "recordings": [
    {
      "id": 17,
      "view_url": "/api/webrtc/recordings/17/view",
      "download_url": "/api/webrtc/recordings/17/download",
      "file_path": "recordings/claim_123456/recording_123456_user_1qhmzk3j66u_20250929_133421_3c5ecd3e.webm"
    }
  ]
}
```

---

## 🌐 Production URLs

### **For Production Environment:**

#### **Replace localhost with your domain:**
```
Production View URL: https://yourdomain.com/api/webrtc/recordings/17/view
Production Download URL: https://yourdomain.com/api/webrtc/recordings/17/download
Production Direct File URL: https://yourdomain.com/uploads/recordings/claim_123456/recording_123456_user_1qhmzk3j66u_20250929_133421_3c5ecd3e.webm
```

---

## 📱 Frontend Usage

### **JavaScript/React:**
```javascript
// Get recording info
const response = await fetch('http://localhost:5000/api/webrtc/recordings/17');
const recording = await response.json();

// Construct full URLs
const baseUrl = 'http://localhost:5000';
const viewUrl = `${baseUrl}${recording.view_url}`;
const downloadUrl = `${baseUrl}${recording.download_url}`;

// Use URLs
console.log('View URL:', viewUrl);
console.log('Download URL:', downloadUrl);

// Open video in new tab
window.open(viewUrl, '_blank');

// Download video
const downloadLink = document.createElement('a');
downloadLink.href = downloadUrl;
downloadLink.download = recording.filename || 'video.webm';
downloadLink.click();
```

### **HTML:**
```html
<!-- View Video -->
<video controls>
  <source src="http://localhost:5000/api/webrtc/recordings/17/view" type="video/webm">
  Your browser does not support the video tag.
</video>

<!-- Download Link -->
<a href="http://localhost:5000/api/webrtc/recordings/17/download" download>
  Download Video
</a>
```

---

## 🔧 Backend Configuration

### **Static File Serving (Optional):**

#### **Add to FastAPI app:**
```python
from fastapi.staticfiles import StaticFiles

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
```

#### **Then you can access files directly:**
```
http://localhost:5000/uploads/recordings/claim_123456/recording_123456_user_1qhmzk3j66u_20250929_133421_3c5ecd3e.webm
```

---

## 📊 URL Summary

| Method | URL Format | Purpose |
|--------|------------|---------|
| **API View** | `http://localhost:5000/api/webrtc/recordings/{id}/view` | Stream video in browser |
| **API Download** | `http://localhost:5000/api/webrtc/recordings/{id}/download` | Download video file |
| **Direct File** | `http://localhost:5000/uploads/{file_path}` | Direct file access |
| **Static File** | `http://localhost:5000/static/uploads/{file_path}` | Static file serving |

---

## 🎯 Recommended Usage

### **For Web Applications:**
- Use **API View URL** for streaming videos in `<video>` tags
- Use **API Download URL** for download links

### **For Direct File Access:**
- Use **Direct File URL** if static file serving is configured
- Use **API URLs** for better control and security

### **For Mobile Applications:**
- Use **API URLs** for better error handling and authentication

---

## 🚀 Quick Access Commands

### **Get All Video URLs for a Claim:**
```bash
curl -X GET "http://localhost:5000/api/webrtc/claims/123456/media" | jq '.recordings[] | {id, view_url, download_url, file_path}'
```

### **Get Specific Recording URLs:**
```bash
curl -X GET "http://localhost:5000/api/webrtc/recordings/17" | jq '{id, view_url, download_url, file_path}'
```

### **Test Video Access:**
```bash
# Test view URL
curl -I "http://localhost:5000/api/webrtc/recordings/17/view"

# Test download URL
curl -I "http://localhost:5000/api/webrtc/recordings/17/download"
```

---

## 🎉 Complete Video Access System

The system provides multiple ways to access videos:

1. **✅ API Endpoints** - Recommended for web applications
2. **✅ Direct File Access** - For direct file serving
3. **✅ Database Storage** - Folder paths stored in view_url field
4. **✅ Multiple URL Formats** - Flexible access methods

**Video ka full URL ready hai!** 🎉
