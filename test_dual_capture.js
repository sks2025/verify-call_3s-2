// Test function for dual image capture API
// You can run this in the browser console to test the API

async function testDualImageCapture() {
  console.log('🧪 Testing dual image capture API...');
  
  try {
    // Create headers exactly like your code
    const myHeaders = new Headers();
    myHeaders.append("Content-Type", "application/json");

    // Create test image data (1x1 pixel PNG)
    const testImageData = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==";
    
    // Prepare request data exactly like your code
    const raw = JSON.stringify({
      "meeting_id": "422e18c3",
      "doctor_image_data": testImageData,
      "patient_image_data": testImageData,
      "image_format": "png"
    });

    // Create request options exactly like your code
    const requestOptions = {
      method: "POST",
      headers: myHeaders,
      body: raw,
      redirect: "follow"
    };
    
    console.log('📤 Sending request with your exact format...');
    
    const response = await fetch('http://localhost:5000/api/webrtc/images/capture-dual', requestOptions);
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    const result = await response.json();
    console.log('✅ API Response:', result);
    
    return result;
    
  } catch (error) {
    console.error('❌ Error:', error);
    throw error;
  }
}

// Test function to get all images for a meeting
async function getMeetingImages(meetingId = "422e18c3") {
  console.log(`📋 Getting images for meeting: ${meetingId}`);
  
  try {
    const response = await fetch(`http://localhost:5000/api/webrtc/images/${meetingId}`);
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    const images = await response.json();
    console.log('📸 Meeting Images:', images);
    
    return images;
    
  } catch (error) {
    console.error('❌ Error:', error);
    throw error;
  }
}

// Usage examples:
console.log('🚀 Dual Image Capture Test Functions Loaded!');
console.log('📝 Usage:');
console.log('  testDualImageCapture() - Test dual image capture API');
console.log('  getMeetingImages() - Get all images for meeting 422e18c3');
console.log('  getMeetingImages("your-meeting-id") - Get images for specific meeting');

// Export functions for use
window.testDualImageCapture = testDualImageCapture;
window.getMeetingImages = getMeetingImages;
