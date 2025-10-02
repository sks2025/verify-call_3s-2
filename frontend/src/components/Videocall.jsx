import React, { useState, useRef, useEffect, useCallback } from 'react';
import { 
  Video, 
  VideoOff, 
  Mic, 
  MicOff, 
  Phone, 
  PhoneOff, 
  Share2, 
  Copy, 
  Users, 
  Settings,
  MessageCircle,
  Maximize,
  Minimize,
  Square,
  Camera,
  User,
  Users
} from 'lucide-react';
import VideoSaveProgressComponent from './VideoSaveProgress';

const Videocall = ({ claimId, userRole = 'doctor' }) => {
  // State management
  const [isVideoOn, setIsVideoOn] = useState(true);
  const [isAudioOn, setIsAudioOn] = useState(true);
  const [isInCall, setIsInCall] = useState(false);
  const [isWaiting, setIsWaiting] = useState(false);
  const [participants, setParticipants] = useState([]);
  const [meetingId, setMeetingId] = useState('');
  const [showShareModal, setShowShareModal] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [chatMessages, setChatMessages] = useState([]);
  const [showChat, setShowChat] = useState(false);
  const [newMessage, setNewMessage] = useState('');
  const [isRecording, setIsRecording] = useState(false);
  const [mediaRecorder, setMediaRecorder] = useState(null);
  const [recordedChunks, setRecordedChunks] = useState([]);
  
  // Video save progress state
  const [videoSaveProgress, setVideoSaveProgress] = useState(null);
  const [showVideoSaveProgress, setShowVideoSaveProgress] = useState(false);

  // Refs for video elements and WebRTC
  const localVideoRef = useRef(null);
  const remoteVideoRef = useRef(null);
  const localStreamRef = useRef(null);
  const peerConnectionRef = useRef(null);
  const socketRef = useRef(null);

  // WebRTC configuration
  const rtcConfig = {
    iceServers: [
      { urls: 'stun:stun.l.google.com:19302' },
      { urls: 'stun:stun1.l.google.com:19302' }
    ]
  };

  // Generate unique meeting ID
  const generateMeetingId = () => {
    return Math.random().toString(36).substring(2, 15) + Math.random().toString(36).substring(2, 15);
  };

  // Initialize local media stream
  const initializeLocalStream = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: true,
        audio: true
      });
      
      localStreamRef.current = stream;
      if (localVideoRef.current) {
        localVideoRef.current.srcObject = stream;
      }
      
      return stream;
    } catch (error) {
      console.error('Error accessing media devices:', error);
      alert('Unable to access camera and microphone. Please check permissions.');
    }
  }, []);

  // Create peer connection
  const createPeerConnection = useCallback(() => {
    const peerConnection = new RTCPeerConnection(rtcConfig);
    
    // Add local stream to peer connection
    if (localStreamRef.current) {
      localStreamRef.current.getTracks().forEach(track => {
        peerConnection.addTrack(track, localStreamRef.current);
      });
    }

    // Handle remote stream
    peerConnection.ontrack = (event) => {
      const remoteStream = event.streams[0];
      if (remoteVideoRef.current) {
        remoteVideoRef.current.srcObject = remoteStream;
      }
    };

    // Handle ICE candidates
    peerConnection.onicecandidate = (event) => {
      if (event.candidate && socketRef.current) {
        socketRef.current.emit('ice-candidate', {
          candidate: event.candidate,
          meetingId: meetingId
        });
      }
    };

    return peerConnection;
  }, [meetingId]);

  // Start a new meeting
  const startMeeting = async () => {
    const newMeetingId = generateMeetingId();
    setMeetingId(newMeetingId);
    setIsWaiting(true);
    
    try {
      await initializeLocalStream();
      peerConnectionRef.current = createPeerConnection();
      
      // In a real implementation, you would connect to a signaling server
      // For now, we'll simulate the connection
      setTimeout(() => {
        setIsWaiting(false);
        setIsInCall(true);
        setParticipants([{ id: 1, name: 'You', isVideoOn: true, isAudioOn: true }]);
      }, 2000);
      
    } catch (error) {
      console.error('Error starting meeting:', error);
      setIsWaiting(false);
    }
  };

  // Join existing meeting
  const joinMeeting = async (meetingIdToJoin) => {
    setMeetingId(meetingIdToJoin);
    setIsWaiting(true);
    
    try {
      await initializeLocalStream();
      peerConnectionRef.current = createPeerConnection();
      
      // In a real implementation, you would connect to the signaling server
      // and join the existing meeting
      setTimeout(() => {
        setIsWaiting(false);
        setIsInCall(true);
        setParticipants([
          { id: 1, name: 'Host', isVideoOn: true, isAudioOn: true },
          { id: 2, name: 'You', isVideoOn: true, isAudioOn: true }
        ]);
      }, 2000);
      
    } catch (error) {
      console.error('Error joining meeting:', error);
      setIsWaiting(false);
    }
  };

  // Save location to backend
  const saveLocationToBackend = async (userRole) => {
    try {
      if (!claimId) {
        console.warn('No claimId available for location saving');
        return;
      }

      console.log('📍 Getting current location...');
      
      // Get current location
      const location = await new Promise((resolve, reject) => {
        if (!navigator.geolocation) {
          reject(new Error('Geolocation is not supported'));
          return;
        }

        navigator.geolocation.getCurrentPosition(
          (position) => {
            resolve({
              latitude: position.coords.latitude,
              longitude: position.coords.longitude,
              accuracy: position.coords.accuracy
            });
          },
          (error) => reject(error),
          { enableHighAccuracy: true, timeout: 10000, maximumAge: 300000 }
        );
      });

      console.log('📍 Location obtained:', location);

      const locationData = {
        claim_id: claimId,
        user_role: userRole,
        latitude: location.latitude,
        longitude: location.longitude,
        accuracy: location.accuracy,
        address: `${location.latitude.toFixed(4)}, ${location.longitude.toFixed(4)}`
      };

      console.log('📍 Saving location to backend:', locationData);

      const response = await fetch('http://localhost:5000/api/webrtc/locations/save', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(locationData)
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(`Failed to save location: ${errorData.detail || 'Unknown error'}`);
      }

      const result = await response.json();
      console.log('✅ Location saved successfully:', result);
      
    } catch (error) {
      console.error('❌ Error saving location:', error);
      // Don't throw error to avoid breaking video functionality
    }
  };

  // Toggle video with automatic location saving
  const toggleVideo = async () => {
    if (localStreamRef.current) {
      const videoTrack = localStreamRef.current.getVideoTracks()[0];
      if (videoTrack) {
        const wasVideoOn = isVideoOn;
        videoTrack.enabled = !isVideoOn;
        setIsVideoOn(!isVideoOn);
        
        // If video was turned ON (not off), save location automatically
        if (!wasVideoOn) {
          console.log('📹 Video turned ON - saving location automatically...');
          try {
            await saveLocationToBackend(userRole);
          } catch (error) {
            console.error('❌ Failed to save location when video turned on:', error);
            // Show a simple alert for permission if needed
            if (error.name === 'NotAllowedError') {
              alert('Location permission is required for this feature. Please allow location access in your browser settings.');
            }
          }
        }
      }
    }
  };

  // Toggle audio
  const toggleAudio = () => {
    if (localStreamRef.current) {
      const audioTrack = localStreamRef.current.getAudioTracks()[0];
      if (audioTrack) {
        audioTrack.enabled = !isAudioOn;
        setIsAudioOn(!isAudioOn);
      }
    }
  };

  // Screen Recording Functions
  const startScreenRecording = async () => {
    try {
      console.log('🎥 Starting screen recording...');
      
      // Get screen capture stream
      const screenStream = await navigator.mediaDevices.getDisplayMedia({
        video: {
          width: { ideal: 1920 },
          height: { ideal: 1080 },
          frameRate: { ideal: 30 }
        },
        audio: true // Include system audio
      });

      // Create MediaRecorder
      const recorder = new MediaRecorder(screenStream, {
        mimeType: 'video/webm;codecs=vp9'
      });

      setRecordedChunks([]);

      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          setRecordedChunks(prev => [...prev, event.data]);
        }
      };

      recorder.onstop = () => {
        console.log('🎥 Screen recording stopped');
        processRecording();
      };

      recorder.start(1000); // Record in 1-second chunks
      setMediaRecorder(recorder);
      setIsRecording(true);
      
      console.log('✅ Screen recording started');
      
    } catch (error) {
      console.error('❌ Error starting screen recording:', error);
    }
  };

  const stopScreenRecording = () => {
    if (mediaRecorder && isRecording) {
      console.log('🛑 Stopping screen recording...');
      mediaRecorder.stop();
      setIsRecording(false);
    }
  };

  const processRecording = async () => {
    if (recordedChunks.length === 0) {
      console.log('⚠️ No recording data to process');
      return;
    }

    try {
      console.log('🔄 Processing recording...');
      
      // Show progress: Processing started
      setVideoSaveProgress({
        stage: 'processing',
        progress: 10,
        message: 'Processing video data...'
      });
      setShowVideoSaveProgress(true);
      
      // Create blob from recorded chunks
      const blob = new Blob(recordedChunks, { type: 'video/webm' });
      
      // Show progress: Blob created
      setVideoSaveProgress({
        stage: 'converting',
        progress: 30,
        message: 'Converting video format...'
      });
      
      // Convert to base64
      const base64Data = await blobToBase64(blob);
      
      // Show progress: Conversion complete
      setVideoSaveProgress({
        stage: 'uploading',
        progress: 60,
        message: 'Uploading video to server...'
      });
      
      // Calculate duration (approximate)
      const duration = recordedChunks.length; // Rough estimate in seconds
      
      // Save to backend
      await saveRecordingToBackend(base64Data, duration, blob.size);
      
      // Show progress: Complete
      setVideoSaveProgress({
        stage: 'completed',
        progress: 100,
        message: 'Video saved successfully!'
      });
      
      console.log('✅ Recording processed and saved');
      
      // Hide progress after 3 seconds
      setTimeout(() => {
        setShowVideoSaveProgress(false);
        setVideoSaveProgress(null);
      }, 3000);
      
    } catch (error) {
      console.error('❌ Error processing recording:', error);
      
      // Show progress: Error
      setVideoSaveProgress({
        stage: 'error',
        progress: 0,
        message: 'Failed to save video. Please try again.'
      });
      
      // Hide progress after 3 seconds
      setTimeout(() => {
        setShowVideoSaveProgress(false);
        setVideoSaveProgress(null);
      }, 3000);
    }
  };

  const blobToBase64 = (blob) => {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => {
        const base64 = reader.result;
        // Remove data URL prefix
        const base64Data = base64.split(',')[1];
        resolve(base64Data);
      };
      reader.onerror = reject;
      reader.readAsDataURL(blob);
    });
  };

  const saveRecordingToBackend = async (base64Data, duration, fileSize) => {
    try {
      const recordingData = {
        meeting_id: meetingId || 'doctor_session',
        user_id: 'doctor_001',
        user_name: 'Dr. Smith',
        claim_id: claimId || null,
        video_data: base64Data,
        video_format: 'webm',
        duration_seconds: duration,
        recording_type: 'screen'
      };

      console.log('💾 Saving recording to backend...', {
        meetingId: meetingId || 'doctor_session',
        duration,
        fileSize: `${(fileSize / 1024 / 1024).toFixed(2)} MB`
      });

      const response = await fetch('http://localhost:5000/api/webrtc/recordings/save', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(recordingData)
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const result = await response.json();
      console.log('✅ Recording saved successfully:', result);
      
    } catch (error) {
      console.error('❌ Error saving recording to backend:', error);
      throw error;
    }
  };

  const toggleScreenRecording = async () => {
    try {
      if (!isRecording) {
        await startScreenRecording();
      } else {
        stopScreenRecording();
      }
    } catch (error) {
      console.error('Error toggling screen recording:', error);
    }
  };

  // Dual Image Capture Function
  const captureBothImages = async () => {
    try {
      console.log('📸 Capturing both doctor and patient images...');
      
      // Capture doctor image (local video)
      let doctorCanvas = document.createElement('canvas');
      let doctorContext = doctorCanvas.getContext('2d');
      
      if (!localVideoRef.current || !localStreamRef.current) {
        throw new Error('No local video available for doctor image');
      }
      
      doctorCanvas.width = 640;
      doctorCanvas.height = 480;
      doctorContext.drawImage(localVideoRef.current, 0, 0, doctorCanvas.width, doctorCanvas.height);
      
      // Capture patient image (remote video or create placeholder)
      let patientCanvas = document.createElement('canvas');
      let patientContext = patientCanvas.getContext('2d');
      
      patientCanvas.width = 640;
      patientCanvas.height = 480;
      
      if (remoteVideoRef.current) {
        // If remote video is available, capture it
        patientContext.drawImage(remoteVideoRef.current, 0, 0, patientCanvas.width, patientCanvas.height);
        console.log('📸 Captured remote video for patient image');
      } else {
        // If no remote video, create a placeholder image
        patientContext.fillStyle = '#1f2937'; // Gray background
        patientContext.fillRect(0, 0, patientCanvas.width, patientCanvas.height);
        
        // Add text
        patientContext.fillStyle = '#ffffff';
        patientContext.font = '24px Arial';
        patientContext.textAlign = 'center';
        patientContext.fillText('Patient Video', patientCanvas.width / 2, patientCanvas.height / 2 - 20);
        patientContext.fillText('Not Available', patientCanvas.width / 2, patientCanvas.height / 2 + 20);
        
        console.log('📸 Created placeholder for patient image (no remote video)');
      }
      
      // Convert both to base64
      const doctorBase64 = doctorCanvas.toDataURL('image/png').split(',')[1];
      const patientBase64 = patientCanvas.toDataURL('image/png').split(',')[1];
      
      // Save both to backend in one request
      await saveDualImagesToBackend(doctorBase64, patientBase64);
      
      console.log('✅ Both images captured and saved');
      
    } catch (error) {
      console.error('❌ Error capturing both images:', error);
    }
  };

  // Image Capture Functions
  const captureScreenshot = async (imageType = 'screenshot') => {
    try {
      console.log(`📸 Capturing ${imageType}...`);
      
      let canvas = document.createElement('canvas');
      let context = canvas.getContext('2d');
      
      if (imageType === 'screenshot') {
        // Capture the video call container area - try multiple selectors
        let videoContainer = document.querySelector('.relative.h-screen');
        if (!videoContainer) {
          videoContainer = document.querySelector('.min-h-screen.bg-gray-900');
        }
        if (!videoContainer) {
          videoContainer = document.querySelector('.absolute.inset-0.bg-black');
        }
        if (!videoContainer) {
          // Fallback: use the main container
          videoContainer = document.querySelector('body');
        }
        
        if (!videoContainer) {
          throw new Error('Video container not found');
        }
        
        const rect = videoContainer.getBoundingClientRect();
        canvas.width = rect.width;
        canvas.height = rect.height;
        
        // Fill background
        context.fillStyle = '#1f2937'; // Gray background
        context.fillRect(0, 0, canvas.width, canvas.height);
        
        // Draw remote video if available (main video)
        if (remoteVideoRef.current) {
          try {
            const remoteRect = remoteVideoRef.current.getBoundingClientRect();
            const scaleX = canvas.width / window.innerWidth;
            const scaleY = canvas.height / window.innerHeight;
            
            context.drawImage(
              remoteVideoRef.current,
              remoteRect.left * scaleX,
              remoteRect.top * scaleY,
              remoteRect.width * scaleX,
              remoteRect.height * scaleY
            );
          } catch (e) {
            console.log('Could not draw remote video:', e);
          }
        }
        
        // Draw local video if available (overlay)
        if (localVideoRef.current && localStreamRef.current) {
          try {
            const localRect = localVideoRef.current.getBoundingClientRect();
            const scaleX = canvas.width / window.innerWidth;
            const scaleY = canvas.height / window.innerHeight;
            
            context.drawImage(
              localVideoRef.current,
              localRect.left * scaleX,
              localRect.top * scaleY,
              localRect.width * scaleX,
              localRect.height * scaleY
            );
          } catch (e) {
            console.log('Could not draw local video:', e);
          }
        }
        
      } else if (imageType === 'selfie') {
        // Capture selfie (local video only)
        if (!localVideoRef.current || !localStreamRef.current) {
          throw new Error('No local video available for selfie');
        }
        
        canvas.width = 640;
        canvas.height = 480;
        context.drawImage(localVideoRef.current, 0, 0, canvas.width, canvas.height);
      } else if (imageType === 'patient_image') {
        // Capture patient image (remote video only)
        if (!remoteVideoRef.current) {
          throw new Error('No remote video available for patient image');
        }
        
        canvas.width = 640;
        canvas.height = 480;
        context.drawImage(remoteVideoRef.current, 0, 0, canvas.width, canvas.height);
      }
      
      // Convert to base64
      const base64Data = canvas.toDataURL('image/png').split(',')[1];
      
      // Save to backend
      await saveImageToBackend(base64Data, imageType);
      
      console.log(`✅ ${imageType} captured and saved`);
      
    } catch (error) {
      console.error(`❌ Error capturing ${imageType}:`, error);
    }
  };

  const saveImageToBackend = async (base64Data, imageType) => {
    try {
      // Determine user attribution based on image type
      let userId, userName;
      
      if (imageType === 'patient_image') {
        // Doctor capturing patient's image
        userId = 'patient_001';
        userName = 'Patient';
      } else {
        // Doctor capturing their own image or screenshot
        userId = 'doctor_001';
        userName = 'Dr. Smith';
      }
      
      const imageData = {
        meeting_id: meetingId || 'doctor_session',
        user_id: userId,
        user_name: userName,
        image_data: base64Data,
        image_format: 'png',
        image_type: imageType
      };

      console.log('💾 Saving image to backend...', {
        meetingId: meetingId || 'doctor_session',
        imageType,
        fileSize: `${(base64Data.length / 1024).toFixed(2)} KB`
      });

      const response = await fetch('http://localhost:5000/api/webrtc/images/capture', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(imageData)
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const result = await response.json();
      console.log('✅ Image saved successfully:', result);
      
    } catch (error) {
      console.error('❌ Error saving image to backend:', error);
      throw error;
    }
  };

  const saveDualImagesToBackend = async (doctorBase64, patientBase64) => {
    try {
      // Create headers
      const myHeaders = new Headers();
      myHeaders.append("Content-Type", "application/json");

      // Prepare request data
      const dualImageData = {
        meeting_id: meetingId || 'doctor_session',
        claim_id: claimId || null,
        doctor_image_data: doctorBase64,
        patient_image_data: patientBase64,
        image_format: 'png'
      };

      // Create request options
      const requestOptions = {
        method: "POST",
        headers: myHeaders,
        body: JSON.stringify(dualImageData),
        redirect: "follow"
      };

      console.log('💾 Saving dual images to backend...', {
        meetingId: meetingId || 'doctor_session',
        claimId: claimId || 'null',
        doctorImageSize: `${(doctorBase64.length / 1024).toFixed(2)} KB`,
        patientImageSize: `${(patientBase64.length / 1024).toFixed(2)} KB`
      });

      // Make API call
      const response = await fetch('http://localhost:5000/api/webrtc/images/capture-dual', requestOptions);

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const result = await response.json();
      console.log('✅ Dual images saved successfully:', result);
      
      return result;
      
    } catch (error) {
      console.error('❌ Error saving dual images to backend:', error);
      throw error;
    }
  };

  // End call
  const endCall = () => {
    if (localStreamRef.current) {
      localStreamRef.current.getTracks().forEach(track => track.stop());
    }
    
    if (peerConnectionRef.current) {
      peerConnectionRef.current.close();
    }
    
    setIsInCall(false);
    setIsWaiting(false);
    setParticipants([]);
    setMeetingId('');
  };

  // Copy meeting link
  const copyMeetingLink = () => {
    const link = `${window.location.origin}/video-call?meeting=${meetingId}`;
    navigator.clipboard.writeText(link);
    alert('Meeting link copied to clipboard!');
  };

  // Share meeting link
  const shareMeetingLink = () => {
    const link = `${window.location.origin}/video-call?meeting=${meetingId}`;
    
    if (navigator.share) {
      navigator.share({
        title: 'Join Video Call',
        text: 'Join my video call',
        url: link
      });
    } else {
      copyMeetingLink();
    }
  };

  // Toggle fullscreen
  const toggleFullscreen = () => {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen();
      setIsFullscreen(true);
    } else {
      document.exitFullscreen();
      setIsFullscreen(false);
    }
  };

  // Send chat message
  const sendMessage = () => {
    if (newMessage.trim()) {
      setChatMessages(prev => [...prev, {
        id: Date.now(),
        sender: 'You',
        message: newMessage,
        timestamp: new Date()
      }]);
      setNewMessage('');
    }
  };

  // Auto-save location on page load
  useEffect(() => {
    const autoSaveLocation = async () => {
      if (claimId) {
        console.log('🚀 Auto-saving location on page load...');
        try {
          await saveLocationToBackend(userRole);
        } catch (error) {
          console.error('❌ Failed to auto-save location on page load:', error);
          // Show a simple alert for permission if needed
          if (error.name === 'NotAllowedError') {
            alert('Location permission is required for this feature. Please allow location access in your browser settings.');
          }
        }
      }
    };
    
    // Delay auto-save to allow page to fully load
    const timer = setTimeout(autoSaveLocation, 1000);
    return () => clearTimeout(timer);
  }, [claimId, userRole]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (localStreamRef.current) {
        localStreamRef.current.getTracks().forEach(track => track.stop());
      }
      if (peerConnectionRef.current) {
        peerConnectionRef.current.close();
      }
    };
  }, []);

  // Check for meeting ID in URL
  useEffect(() => {
    const urlParams = new URLSearchParams(window.location.search);
    const meetingIdFromUrl = urlParams.get('meeting');
    if (meetingIdFromUrl) {
      joinMeeting(meetingIdFromUrl);
    }
  }, []);

  if (isWaiting) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-900 via-purple-900 to-indigo-900 flex items-center justify-center">
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-8 text-center max-w-md w-full mx-4">
          <div className="animate-spin rounded-full h-16 w-16 border-4 border-white/30 border-t-white mx-auto mb-6"></div>
          <h2 className="text-2xl font-bold text-white mb-2">
            {meetingId ? 'Joining Meeting...' : 'Starting Meeting...'}
          </h2>
          <p className="text-white/70 mb-4">
            {meetingId ? `Meeting ID: ${meetingId}` : 'Please wait while we set up your video call'}
          </p>
          <div className="flex justify-center space-x-2">
            <div className="w-2 h-2 bg-white/50 rounded-full animate-bounce"></div>
            <div className="w-2 h-2 bg-white/50 rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
            <div className="w-2 h-2 bg-white/50 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
          </div>
        </div>
      </div>
    );
  }

  if (!isInCall) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-900 via-purple-900 to-indigo-900 flex items-center justify-center">
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-8 text-center max-w-md w-full mx-4">
          <div className="mb-8">
            <div className="w-20 h-20 bg-white/20 rounded-full flex items-center justify-center mx-auto mb-4">
              <Video className="w-10 h-10 text-white" />
            </div>
            <h1 className="text-3xl font-bold text-white mb-2">Video Call</h1>
            <p className="text-white/70">Start or join a video meeting</p>
          </div>

          <div className="space-y-4">
            <button
              onClick={startMeeting}
              className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 px-6 rounded-xl transition-colors duration-200 flex items-center justify-center space-x-2"
            >
              <Video className="w-5 h-5" />
              <span>Start New Meeting</span>
            </button>

            <div className="relative">
              <input
                type="text"
                placeholder="Enter Meeting ID"
                className="w-full bg-white/20 border border-white/30 rounded-xl px-4 py-3 text-white placeholder-white/50 focus:outline-none focus:ring-2 focus:ring-blue-500"
                onChange={(e) => setMeetingId(e.target.value)}
                value={meetingId}
              />
            </div>

            <button
              onClick={() => joinMeeting(meetingId)}
              disabled={!meetingId}
              className="w-full bg-green-600 hover:bg-green-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white font-semibold py-3 px-6 rounded-xl transition-colors duration-200 flex items-center justify-center space-x-2"
            >
              <Users className="w-5 h-5" />
              <span>Join Meeting</span>
            </button>
          </div>

          <div className="mt-8 text-sm text-white/50">
            <p>Your video and audio will be shared with other participants</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className={`min-h-screen bg-gray-900 ${isFullscreen ? 'fixed inset-0 z-50' : ''}`}>
      {/* Video Save Progress Modal */}
      <VideoSaveProgressComponent 
        progress={videoSaveProgress} 
        isVisible={showVideoSaveProgress} 
      />
      
      {/* Main video area */}
      <div className="relative h-screen">
        {/* Doctor interface indicator */}
        <div className="absolute top-4 left-4 z-10 flex items-center space-x-4">
          <div className="bg-blue-600 text-white px-4 py-2 rounded-lg shadow-lg">
            <span className="font-semibold">👨‍⚕️ DOCTOR INTERFACE</span>
          </div>
          
          {/* Recording indicator */}
          {isRecording && (
            <div className="flex items-center space-x-2 bg-red-600 text-white px-4 py-2 rounded-lg shadow-lg">
              <div className="w-3 h-3 bg-white rounded-full animate-pulse"></div>
              <span className="font-semibold">RECORDING</span>
            </div>
          )}
        </div>

        {/* Remote video */}
        <div className="absolute inset-0 bg-black">
          <video
            ref={remoteVideoRef}
            autoPlay
            playsInline
            className="w-full h-full object-cover"
          />
          
          {/* Local video overlay */}
          <div className="absolute top-4 right-4 w-64 h-48 bg-gray-800 rounded-lg overflow-hidden shadow-2xl">
            <video
              ref={localVideoRef}
              autoPlay
              playsInline
              muted
              className="w-full h-full object-cover"
            />
            {!isVideoOn && (
              <div className="absolute inset-0 bg-gray-800 flex items-center justify-center">
                <VideoOff className="w-8 h-8 text-white" />
              </div>
            )}
          </div>

          {/* Participants info */}
          <div className="absolute top-4 left-4 bg-black/50 backdrop-blur-sm rounded-lg px-4 py-2">
            <div className="flex items-center space-x-2 text-white">
              <Users className="w-4 h-4" />
              <span className="text-sm font-medium">{participants.length} participants</span>
            </div>
          </div>

          {/* Meeting ID display */}
          <div className="absolute top-4 left-1/2 transform -translate-x-1/2 bg-black/50 backdrop-blur-sm rounded-lg px-4 py-2">
            <div className="flex items-center space-x-2 text-white">
              <span className="text-sm font-medium">Meeting ID: {meetingId}</span>
              <button
                onClick={copyMeetingLink}
                className="text-blue-400 hover:text-blue-300"
              >
                <Copy className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>

        {/* Doctor Control bar - Screen Recording + Image Capture */}
        <div className="absolute bottom-0 left-0 right-0 bg-black/50 backdrop-blur-sm">
          <div className="flex items-center justify-center space-x-4 p-4">
            {/* Image Capture - Screenshot */}
            <button
              onClick={() => captureScreenshot('screenshot')}
              className="p-4 rounded-full bg-white/20 hover:bg-white/30 text-white transition-colors duration-200"
              title="Capture screenshot"
            >
              <Camera className="w-8 h-8" />
            </button>

            {/* Image Capture - Selfie */}
            <button
              onClick={() => captureScreenshot('selfie')}
              className="p-4 rounded-full bg-white/20 hover:bg-white/30 text-white transition-colors duration-200"
              title="Capture doctor selfie"
            >
              <User className="w-8 h-8" />
            </button>

            {/* Image Capture - Patient Image */}
            <button
              onClick={() => captureScreenshot('patient_image')}
              className="p-4 rounded-full bg-white/20 hover:bg-white/30 text-white transition-colors duration-200"
              title="Capture patient image"
            >
              <Users className="w-8 h-8" />
            </button>

            {/* Dual Image Capture - Both Doctor and Patient */}
            <button
              onClick={captureBothImages}
              className="p-4 rounded-full bg-blue-600 hover:bg-blue-700 text-white transition-colors duration-200"
              title="Capture both doctor and patient images"
            >
              <Camera className="w-8 h-8" />
            </button>

            {/* Screen Recording toggle */}
            <button
              onClick={toggleScreenRecording}
              className={`p-4 rounded-full transition-colors duration-200 ${
                isRecording 
                  ? 'bg-red-600 hover:bg-red-700 text-white animate-pulse' 
                  : 'bg-white/20 hover:bg-white/30 text-white'
              }`}
              title={isRecording ? 'Stop recording' : 'Start screen recording'}
            >
              <Square className="w-8 h-8" />
            </button>
          </div>
        </div>

        {/* Chat sidebar */}
        {showChat && (
          <div className="absolute right-0 top-0 bottom-0 w-80 bg-black/80 backdrop-blur-sm border-l border-white/20">
            <div className="h-full flex flex-col">
              <div className="p-4 border-b border-white/20">
                <h3 className="text-white font-semibold">Chat</h3>
              </div>
              
              <div className="flex-1 overflow-y-auto p-4 space-y-3">
                {chatMessages.map((message) => (
                  <div key={message.id} className="text-white">
                    <div className="text-sm text-gray-300">{message.sender}</div>
                    <div className="bg-white/20 rounded-lg p-2 mt-1">{message.message}</div>
                  </div>
                ))}
              </div>
              
              <div className="p-4 border-t border-white/20">
                <div className="flex space-x-2">
                  <input
                    type="text"
                    value={newMessage}
                    onChange={(e) => setNewMessage(e.target.value)}
                    placeholder="Type a message..."
                    className="flex-1 bg-white/20 border border-white/30 rounded-lg px-3 py-2 text-white placeholder-white/50 focus:outline-none focus:ring-2 focus:ring-blue-500"
                    onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
                  />
                  <button
                    onClick={sendMessage}
                    className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition-colors duration-200"
                  >
                    Send
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default Videocall;