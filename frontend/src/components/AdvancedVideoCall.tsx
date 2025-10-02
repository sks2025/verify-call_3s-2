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
  Monitor,
  MonitorOff,
  Volume2,
  VolumeX,
  MoreVertical,
  Camera,
  User,
  Wifi,
  WifiOff,
  CameraIcon
} from 'lucide-react';
import { WebRTCService, WebRTCUtils, Participant, ChatMessage, VideoSaveProgress } from '../services/webrtc';
import LocationPermissionPopup from './LocationPermissionPopup';
import VideoSaveProgressComponent from './VideoSaveProgress';
import { useLocationPermission } from '../hooks/useLocationPermission';

interface AdvancedVideoCallProps {
  onMeetingEnd?: () => Promise<boolean>;
  initialMeetingId?: string;
  participantName?: string;
  userRole?: string;
  isLoggedIn?: boolean;
  claimId?: number | string; // Can be numeric ID or alphanumeric claim number
  autoJoin?: boolean;
}

const AdvancedVideoCall: React.FC<AdvancedVideoCallProps> = ({
  onMeetingEnd,
  initialMeetingId,
  participantName = 'User',
  userRole = 'patient',
  isLoggedIn = false,
  claimId,
  autoJoin = true
}) => {
  // Location permission management
  const {
    permissionState,
    isPopupVisible,
    showPermissionPopup,
    hidePermissionPopup,
    requestPermission
  } = useLocationPermission();
  // State management
  const [isVideoOn, setIsVideoOn] = useState(true);
  const [isAudioOn, setIsAudioOn] = useState(true);
  const [isScreenSharing, setIsScreenSharing] = useState(false);
  const [isInCall, setIsInCall] = useState(false);
  const [isWaiting, setIsWaiting] = useState(false);
  const [participants, setParticipants] = useState<Participant[]>([]);
  const [meetingId, setMeetingId] = useState(initialMeetingId || '');
  const [showShareModal, setShowShareModal] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [chatMessages, setChatMessages] = useState<any[]>([]);
  const [showChat, setShowChat] = useState(false);
  const [newMessage, setNewMessage] = useState('');
  const [connectionStatus, setConnectionStatus] = useState<'connected' | 'connecting' | 'disconnected'>('disconnected');
  const [error, setError] = useState<string | null>(null);
  const [showParticipants, setShowParticipants] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [videoLoading, setVideoLoading] = useState(true);
  const [videoError, setVideoError] = useState<string | null>(null);
  const [hasRemoteStream, setHasRemoteStream] = useState(false);
  const [isInitializingVideo, setIsInitializingVideo] = useState(false);

  const [doctorImageData, setDoctorImageData] = useState<string | null>(null);
  const [patientImageData, setPatientImageData] = useState<string | null>(null);
  
  // Video save progress state
  const [videoSaveProgress, setVideoSaveProgress] = useState<VideoSaveProgress | null>(null);
  const [showVideoSaveProgress, setShowVideoSaveProgress] = useState(false);

  // Refs for video elements and WebRTC
  const localVideoRef = useRef<HTMLVideoElement>(null);
  const remoteVideoRef = useRef<HTMLVideoElement>(null);
  const screenShareRef = useRef<HTMLVideoElement>(null);
  const webrtcServiceRef = useRef<WebRTCService | null>(null);
  const localStreamRef = useRef<MediaStream | null>(null);
  const screenStreamRef = useRef<MediaStream | null>(null);

  // Initialize WebRTC service
  useEffect(() => {
    if (!WebRTCUtils.isSupported()) {
      setError('WebRTC is not supported in this browser. Please use a modern browser.');
      return;
    }

    webrtcServiceRef.current = new WebRTCService(claimId);
    
    // REMOVED: Auto-save location on page load
    // Location is now completely optional and will not show popup automatically
    // Location will be saved only when user explicitly turns on video
    console.log('📍 Location handling: Silent mode - no automatic popup');
    
    // Set up event handlers
    if (webrtcServiceRef.current) {
      webrtcServiceRef.current.setOnParticipantUpdate((participants) => {
      setParticipants(participants);
    });

    webrtcServiceRef.current.setOnRemoteStream((userId, stream) => {
      console.log('📹 Received remote stream from:', userId, stream);
      setHasRemoteStream(true);
      
      if (remoteVideoRef.current) {
        remoteVideoRef.current.srcObject = stream;
        console.log('📹 Set remote video srcObject');
        
        // Add event listeners for remote video
        remoteVideoRef.current.onloadedmetadata = () => {
          console.log('📹 Remote video metadata loaded');
        };
        
        remoteVideoRef.current.oncanplay = () => {
          console.log('📹 Remote video can play');
        };
        
        remoteVideoRef.current.onerror = (error) => {
          console.error('❌ Remote video element error:', error);
        };
        
        // Play remote video safely
        if (remoteVideoRef.current.paused) {
          remoteVideoRef.current.play().then(() => {
            console.log('✅ Remote video started playing');
          }).catch((error) => {
            // Ignore AbortError as it's expected when multiple play() calls happen
            if (error.name !== 'AbortError') {
              console.error('❌ Error playing remote video:', error);
            }
          });
        }
      }
    });

    webrtcServiceRef.current.setOnConnectionStateChange((userId, state) => {
      console.log(`Connection state for ${userId}: ${state}`);
      if (state === 'connected') {
        setConnectionStatus('connected');
      } else if (state === 'connecting') {
        setConnectionStatus('connecting');
      } else {
        setConnectionStatus('disconnected');
      }
    });

      webrtcServiceRef.current.setOnChatMessage((message: ChatMessage) => {
        setChatMessages(prev => [...prev, message]);
      });

      // Set up video save progress callback
      webrtcServiceRef.current.setOnVideoSaveProgress((progress: VideoSaveProgress) => {
        setVideoSaveProgress(progress);
        setShowVideoSaveProgress(true);
        
        // Hide progress after completion or error
        if (progress.stage === 'completed' || progress.stage === 'error') {
          setTimeout(() => {
            setShowVideoSaveProgress(false);
            setVideoSaveProgress(null);
          }, 3000); // Hide after 3 seconds
        }
      });
    }

    return () => {
      if (webrtcServiceRef.current) {
        webrtcServiceRef.current.destroy();
      }
    };
  }, []);

  // Auto-join meeting if initialMeetingId is provided and autoJoin is true
  useEffect(() => {
    if (initialMeetingId && autoJoin && !isInCall && !isWaiting) {
      console.log('Auto-joining meeting:', initialMeetingId);
      // Add a small delay to ensure WebRTC service is ready
      setTimeout(() => {
        joinMeeting(initialMeetingId);
      }, 1000);
    } else if (initialMeetingId && !autoJoin) {
      console.log('Auto-join disabled for meeting:', initialMeetingId);
      setMeetingId(initialMeetingId);
    }
  }, [initialMeetingId, autoJoin, isInCall, isWaiting]);

  // Ensure video element is properly set up
  useEffect(() => {
    if (localVideoRef.current && localStreamRef.current) {
      console.log('Setting up local video element...');
      
      // Only set srcObject if it's different
      if (localVideoRef.current.srcObject !== localStreamRef.current) {
        localVideoRef.current.srcObject = localStreamRef.current;
      }
      
      // Only play if not already playing
      if (localVideoRef.current.paused) {
        localVideoRef.current.play().then(() => {
          console.log('✅ Local video element playing successfully');
        }).catch((error) => {
          // Ignore AbortError as it's expected when multiple play() calls happen
          if (error.name !== 'AbortError') {
            console.error('❌ Error playing local video element:', error);
          }
        });
      }
    }
  }, [localStreamRef.current]);

  // Initialize local stream
  const initializeLocalStream = useCallback(async () => {
    // Prevent multiple simultaneous initializations
    if (isInitializingVideo) {
      console.log('⚠️ Video initialization already in progress, skipping...');
      return localStreamRef.current;
    }
    
    try {
      setIsInitializingVideo(true);
      console.log('Requesting camera and microphone access...');
      
      // Use WebRTC service to initialize stream
      if (webrtcServiceRef.current) {
        const stream = await webrtcServiceRef.current.initializeLocalStream({
          video: { 
            width: { ideal: 1280 }, 
            height: { ideal: 720 }, 
            frameRate: { ideal: 30 } 
          },
          audio: { 
            echoCancellation: true, 
            noiseSuppression: true,
            autoGainControl: true
          }
        });
        
        console.log('Got local stream from WebRTC service:', stream);
        localStreamRef.current = stream;
        
        // Set the stream to the local video element
        if (localVideoRef.current) {
          localVideoRef.current.srcObject = stream;
          console.log('Set local video srcObject');
          
          // Add event listeners for debugging
          localVideoRef.current.onloadedmetadata = () => {
            console.log('📹 Local video metadata loaded');
          };
          
          localVideoRef.current.oncanplay = () => {
            console.log('📹 Local video can play');
            setVideoLoading(false);
          };
          
          localVideoRef.current.onerror = (error) => {
            console.error('❌ Video element error:', error);
            setVideoError('Video playback error');
            setVideoLoading(false);
          };
          
          // Let the useEffect handle the play() call to avoid conflicts
          console.log('✅ Local video stream set, will be played by useEffect');
        }
        
        return stream;
      } else {
        throw new Error('WebRTC service not initialized');
      }
    } catch (error) {
      console.error('Error initializing local stream:', error);
      setError('Unable to access camera and microphone. Please check permissions.');
      setVideoError('Camera/microphone access denied');
      setVideoLoading(false);
      throw error;
    } finally {
      setIsInitializingVideo(false);
    }
  }, [isInitializingVideo]);

  // Start a new meeting
  const startMeeting = async () => {
    try {
      setIsWaiting(true);
      setError(null);
      
      console.log('Starting meeting...');
      await initializeLocalStream();
      
      if (webrtcServiceRef.current) {
        const newMeetingId = await webrtcServiceRef.current.startMeeting();
        setMeetingId(newMeetingId);
        
        console.log('Meeting started with ID:', newMeetingId);
        
        // Set up real-time connection
        setIsWaiting(false);
        setIsInCall(true);
        setConnectionStatus('connected');
        setParticipants([{
          id: webrtcServiceRef.current?.getUserId() || 'local',
          name: participantName,
          isVideoOn: true,
          isAudioOn: true
        }]);
        
        console.log('Meeting setup complete, video should be visible');
      }
    } catch (error) {
      console.error('Error starting meeting:', error);
      setIsWaiting(false);
      setError('Failed to start meeting. Please try again.');
    }
  };

  // Join existing meeting
  const joinMeeting = async (meetingIdToJoin: string) => {
    try {
      setIsWaiting(true);
      setError(null);
      
      console.log('🚀 Joining meeting:', meetingIdToJoin);
      console.log('🔍 WebRTC service available:', !!webrtcServiceRef.current);
      await initializeLocalStream();
      
      if (webrtcServiceRef.current) {
        await webrtcServiceRef.current.joinMeeting(meetingIdToJoin, participantName);
        setMeetingId(meetingIdToJoin);
        
        console.log('✅ Successfully joined meeting:', meetingIdToJoin);
        
        // Set up real-time connection
        setIsWaiting(false);
        setIsInCall(true);
        setConnectionStatus('connected');
        setParticipants([
          { id: 'host', name: 'Host', isVideoOn: true, isAudioOn: true },
          { id: webrtcServiceRef.current?.getUserId() || 'local', name: participantName, isVideoOn: true, isAudioOn: true }
        ]);
        
        console.log('Meeting join complete, video should be visible');
      }
    } catch (error) {
      console.error('Error joining meeting:', error);
      setIsWaiting(false);
      setError('Failed to join meeting. Please check the meeting ID.');
    }
  };

  // Toggle video with automatic location saving
  const toggleVideo = async () => {
    if (localStreamRef.current) {
      const videoTracks = localStreamRef.current.getVideoTracks();
      const wasVideoOn = isVideoOn;
      
      videoTracks.forEach(track => {
        track.enabled = !track.enabled;
      });
      setIsVideoOn(!isVideoOn);
      console.log('Video toggled:', !isVideoOn);
      
      // If video was turned ON (not off), try to save location silently
      if (!wasVideoOn && webrtcServiceRef.current) {
        console.log('📹 Video turned ON - attempting to save location silently...');
        try {
          // Attempt to save location without showing popup (completely silent)
          await webrtcServiceRef.current.saveLocationToBackend(userRole);
          console.log('✅ Location saved successfully');
        } catch (error) {
          console.log('📍 Location not available (denied or unavailable) - continuing without location');
          // Location is completely optional - no popup, no error shown
        }
      }
    }
  };

  // Toggle audio
  const toggleAudio = () => {
    if (localStreamRef.current) {
      const audioTracks = localStreamRef.current.getAudioTracks();
      audioTracks.forEach(track => {
        track.enabled = !track.enabled;
      });
      setIsAudioOn(!isAudioOn);
      console.log('Audio toggled:', !isAudioOn);
    }
  };

  // Toggle screen sharing
  const toggleScreenShare = async () => {
    try {
      if (!isScreenSharing) {
        const screenStream = await navigator.mediaDevices.getDisplayMedia({
          video: true,
          audio: true
        });
        
        screenStreamRef.current = screenStream;
        
        if (screenShareRef.current) {
          screenShareRef.current.srcObject = screenStream;
        }
        
        setIsScreenSharing(true);
        
        // Handle screen share end
        screenStream.getVideoTracks()[0].onended = () => {
          setIsScreenSharing(false);
          if (screenStreamRef.current) {
            screenStreamRef.current.getTracks().forEach(track => track.stop());
            screenStreamRef.current = null;
          }
        };
      } else {
        if (screenStreamRef.current) {
          screenStreamRef.current.getTracks().forEach(track => track.stop());
          screenStreamRef.current = null;
        }
        setIsScreenSharing(false);
      }
    } catch (error) {
      console.error('Error toggling screen share:', error);
    }
  };

  // Toggle screen recording - Only for doctors
  const toggleScreenRecording = async () => {
    // Prevent patients from using screen recording
    if (userRole !== 'doctor') {
      console.log('Screen recording is only available for doctors');
      return;
    }
    
    try {
      if (!isRecording) {
        if (webrtcServiceRef.current) {
          await webrtcServiceRef.current.startScreenRecording();
          setIsRecording(true);
          console.log('Screen recording started');
        }
      } else {
        if (webrtcServiceRef.current) {
          webrtcServiceRef.current.stopScreenRecording();
          setIsRecording(false);
          console.log('Screen recording stopped');
        }
      }
    } catch (error) {
      console.error('Error toggling screen recording:', error);
      setError('Failed to start screen recording. Please check browser permissions.');
    }
  };

  // Dual Image Capture Function
  const captureBothImages = async () => {
    try {
      console.log('📸 Capturing both doctor and patient images...');
      
      // Capture doctor image (local video)
      let doctorCanvas: HTMLCanvasElement;
      let doctorContext: CanvasRenderingContext2D;
      
      if (!localVideoRef.current || !localStreamRef.current) {
        throw new Error('No local video available for doctor image');
      }
      
      doctorCanvas = document.createElement('canvas');
      doctorCanvas.width = 640;
      doctorCanvas.height = 480;
      doctorContext = doctorCanvas.getContext('2d')!;
      doctorContext.drawImage(localVideoRef.current, 0, 0, doctorCanvas.width, doctorCanvas.height);
      
      // Capture patient image (remote video or create placeholder)
      let patientCanvas: HTMLCanvasElement;
      let patientContext: CanvasRenderingContext2D;
      
      patientCanvas = document.createElement('canvas');
      patientCanvas.width = 640;
      patientCanvas.height = 480;
      patientContext = patientCanvas.getContext('2d')!;
      
      if (remoteVideoRef.current && hasRemoteStream) {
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
      setError('Failed to capture both images. Please try again.');
    }
  };

  // Image Capture Functions
  const captureScreenshot = async (imageType: 'screenshot' | 'selfie' | 'patient_image' = 'screenshot') => {
    try {
      console.log('📸 Capturing screenshot with actual video frames...');
      
      // Capture doctor image from local video (localVideoRef)
      let doctorImageData = '';
      if (localVideoRef.current && localStreamRef.current) {
        const doctorCanvas = document.createElement('canvas');
        doctorCanvas.width = 640;
        doctorCanvas.height = 480;
        const doctorContext = doctorCanvas.getContext('2d')!;
        doctorContext.drawImage(localVideoRef.current, 0, 0, doctorCanvas.width, doctorCanvas.height);
        doctorImageData = doctorCanvas.toDataURL('image/png').split(',')[1];
        setDoctorImageData(doctorImageData);
        console.log('📸 Captured doctor image from local video');
      } else {
        console.warn('⚠️ No local video available for doctor image');
        // Use placeholder if no local video
        doctorImageData = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==";
      }
      
      // Capture patient image from remote video (remoteVideoRef)
      let patientImageData = '';
      if (remoteVideoRef.current && hasRemoteStream) {
        const patientCanvas = document.createElement('canvas');
        patientCanvas.width = 640;
        patientCanvas.height = 480;
        const patientContext = patientCanvas.getContext('2d')!;
        patientContext.drawImage(remoteVideoRef.current, 0, 0, patientCanvas.width, patientCanvas.height);
        patientImageData = patientCanvas.toDataURL('image/png').split(',')[1];
        setPatientImageData(patientImageData);
        console.log('📸 Captured patient image from remote video');
      } else {
        console.warn('⚠️ No remote video available for patient image');
        // Use placeholder if no remote video
        patientImageData = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==";
      }

      const myHeaders = new Headers();
      myHeaders.append("Content-Type", "application/json");

      const raw = JSON.stringify({
        "meeting_id": meetingId || "422e18c3",
        "claim_id": claimId || null,
        "doctor_image_data": doctorImageData,
        "patient_image_data": patientImageData,
        "image_format": "png"
      });

      const requestOptions: RequestInit = {
        method: "POST",
        headers: myHeaders,
        body: raw,
        redirect: "follow" as RequestRedirect
      };

      fetch("http://localhost:5000/api/webrtc/images/capture-dual", requestOptions)
        .then((response) => response.text())
        .then((result) => {
          console.log('✅ Screenshot captured and sent to backend:', result);
        })
        .catch((error) => {
          console.error('❌ Error sending screenshot to backend:', error);
          setError('Failed to send screenshot to backend. Please try again.');
        });
        
    } catch (error) {
      console.error(`❌ Error capturing ${imageType}:`, error);
      setError(`Failed to capture ${imageType}. Please try again.`);
    }
  };

  const saveImageToBackend = async (base64Data: string, imageType: string) => {
    try {
      // Determine user attribution based on image type and current user role
      let userId, userName;
      
      if (userRole === 'doctor') {
        if (imageType === 'patient_image') {
          // Doctor capturing patient's image
          userId = 'patient_001';
          userName = 'Patient';
        } else {
          // Doctor capturing their own image or screenshot
          userId = 'doctor_001';
          userName = 'Dr. Smith';
        }
      } else {
        // Patient capturing (should not happen now, but keeping for safety)
        userId = 'patient_001';
        userName = 'Patient';
      }
      
      const imageData = {
        meeting_id: meetingId || 'current_session',
        user_id: userId,
        user_name: userName,
        image_data: base64Data,
        image_format: 'png',
        image_type: imageType
      };

      console.log('💾 Saving image to backend...', {
        meetingId: meetingId || 'current_session',
        userRole,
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

  const saveDualImagesToBackend = async (doctorBase64: string, patientBase64: string) => {
    try {
      // Create headers
      const myHeaders = new Headers();
      myHeaders.append("Content-Type", "application/json");

      // Prepare request data
      const dualImageData = {
        meeting_id: meetingId || 'current_session',
        doctor_image_data: doctorBase64,
        patient_image_data: patientBase64,
        image_format: 'png'
      };

      // Create request options
      const requestOptions: RequestInit = {
        method: "POST",
        headers: myHeaders,
        body: JSON.stringify(dualImageData),
        redirect: "follow" as RequestRedirect
      };

      console.log('💾 Saving dual images to backend...', {
        meetingId: meetingId || 'current_session',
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

  // End call - now waits for API confirmation
  const endCall = async () => {
    console.log('🎯 End call button clicked - waiting for API confirmation...');

    // Update claim status to "call_completed" if claimId exists
    if (claimId) {
      try {
        const response = await fetch(`http://localhost:5000/api/webrtc/claims/${claimId}/status`, {
          method: "PUT",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            status: "call_completed"
          })
        });

        if (response.ok) {
          const result = await response.json();
          console.log('✅ Claim status updated successfully:', result);
        } else {
          const errorText = await response.text();
          console.error('❌ Failed to update claim status:', response.status, errorText);
        }
      } catch (error) {
        console.error('❌ Error updating claim status:', error);
      }
    } else {
      console.warn('⚠️ No claimId provided, skipping status update');
    }
    
    // Call the onMeetingEnd callback first and wait for API response
    if (onMeetingEnd) {
      try {
        console.log('🎯 Calling onMeetingEnd callback and waiting for API confirmation...');
        const apiSuccess = await onMeetingEnd(); // Wait for the API call to complete
        
        // Only end the call if API was successful
        if (apiSuccess) {
          console.log('✅ API confirmed - now ending the call');
          
          // End the actual call
          if (webrtcServiceRef.current) {
            webrtcServiceRef.current.leaveMeeting();
          }
          
          if (localStreamRef.current) {
            localStreamRef.current.getTracks().forEach(track => track.stop());
          }
          
          if (screenStreamRef.current) {
            screenStreamRef.current.getTracks().forEach(track => track.stop());
          }
          
          setIsInCall(false);
          setIsWaiting(false);
          setParticipants([]);
          setMeetingId('');
          setConnectionStatus('disconnected');
          
          console.log('✅ Call successfully ended after API confirmation');
          
        } else {
          console.log('❌ API failed - call will NOT be ended');
          // Don't end the call if API failed - user stays in the call
        }
        
      } catch (error) {
        console.error('❌ Error in onMeetingEnd callback:', error);
        console.log('❌ Call will NOT be ended due to API failure');
        // Don't end the call if API failed
      }
    } else {
      console.log('⚠️ onMeetingEnd callback not provided - ending call immediately');
      // Fallback if no callback provided
      if (webrtcServiceRef.current) {
        webrtcServiceRef.current.leaveMeeting();
      }
      
      if (localStreamRef.current) {
        localStreamRef.current.getTracks().forEach(track => track.stop());
      }
      
      if (screenStreamRef.current) {
        screenStreamRef.current.getTracks().forEach(track => track.stop());
      }
      
      setIsInCall(false);
      setIsWaiting(false);
      setParticipants([]);
      setMeetingId('');
      setConnectionStatus('disconnected');
    }
  };

  // Copy meeting link
  const copyMeetingLink = async () => {
    if (meetingId) {
      const link = WebRTCUtils.generateMeetingLink(meetingId);
      const success = await WebRTCUtils.copyToClipboard(link);
      if (success) {
        alert('Meeting link copied to clipboard!');
      }
    }
  };

  // Share meeting link
  const shareMeetingLink = async () => {
    if (meetingId) {
      await WebRTCUtils.shareMeetingLink(meetingId, 'Join Video Call', 'Join my video call');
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
    if (newMessage.trim() && webrtcServiceRef.current) {
      webrtcServiceRef.current.sendChatMessage(newMessage);
      setNewMessage('');
    }
  };

  // Check for meeting ID in URL on mount
  useEffect(() => {
    const urlMeetingId = WebRTCUtils.parseMeetingIdFromUrl();
    if (urlMeetingId && !initialMeetingId) {
      joinMeeting(urlMeetingId);
    }
  }, [initialMeetingId]);

  if (error) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-red-900 via-purple-900 to-indigo-900 flex items-center justify-center p-4">
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-8 text-center max-w-lg w-full mx-4">
          <div className="text-red-500 text-6xl mb-4">⚠️</div>
          <h3 className="text-xl font-semibold text-white mb-4">Camera/Microphone Error</h3>
          <p className="text-white/90 mb-6 whitespace-pre-line text-left bg-black/30 p-4 rounded-lg text-sm">
            {error}
          </p>
          <div className="flex gap-3 justify-center">
            <button
              onClick={() => {
                setError(null);
                window.location.reload();
              }}
              className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium"
            >
              🔄 Refresh Page
            </button>
            <button
              onClick={() => setError(null)}
              className="px-6 py-3 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition-colors font-medium"
            >
              Dismiss
            </button>
          </div>
        </div>
      </div>
    );
  }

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
            <h1 className="text-3xl font-bold text-white mb-2">Advanced Video Call</h1>
            <p className="text-white/70">Start or join a video meeting with WebRTC</p>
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
            <p className="mt-2">WebRTC powered • End-to-end encrypted</p>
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
        {/* Remote video / Screen share */}
        <div className="absolute inset-0 bg-black">
          {isScreenSharing ? (
            <video
              ref={screenShareRef}
              autoPlay
              playsInline
              className="w-full h-full object-contain"
            />
          ) : (
            <>
              <video
                ref={remoteVideoRef}
                autoPlay
                playsInline
                className="w-full h-full object-cover"
              />
              {/* Fallback when no remote video */}
              {!hasRemoteStream && (
                <div className="absolute inset-0 flex items-center justify-center">
                  <div className="text-center text-white">
                    <Video className="w-16 h-16 mx-auto mb-4 text-gray-400" />
                    <h3 className="text-xl font-semibold mb-2">Waiting for participants...</h3>
                    <p className="text-gray-400">Share your meeting link to invite others</p>
                    <div className="mt-4 text-sm text-gray-500">
                      Participants: {participants.length}
                    </div>
                  </div>
                </div>
              )}
            </>
          )}
          
          {/* Local video overlay */}
          <div className="absolute top-4 right-4 w-64 h-48 bg-gray-800 rounded-lg overflow-hidden shadow-2xl">
            <video
              ref={localVideoRef}
              autoPlay
              playsInline
              muted
              className="w-full h-full object-cover"
              style={{ backgroundColor: '#1f2937' }}
            />
            {!isVideoOn && (
              <div className="absolute inset-0 bg-gray-800 flex items-center justify-center">
                <VideoOff className="w-8 h-8 text-white" />
              </div>
            )}
            {videoLoading && isVideoOn && (
              <div className="absolute inset-0 bg-gray-800 flex items-center justify-center">
                <div className="text-center text-white">
                  <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-white mx-auto mb-2"></div>
                  <div className="text-sm">Loading video...</div>
                </div>
              </div>
            )}
            {videoError && (
              <div className="absolute inset-0 bg-red-900/80 flex items-center justify-center">
                <div className="text-center text-white">
                  <VideoOff className="w-8 h-8 mx-auto mb-2 text-red-400" />
                  <div className="text-sm text-red-200">{videoError}</div>
                </div>
              </div>
            )}
            {/* Debug info */}
            <div className="absolute bottom-2 left-2 text-xs text-white bg-black/50 px-2 py-1 rounded">
              Local Video {isVideoOn ? 'ON' : 'OFF'}
            </div>
            {/* Recording indicator - Only show for doctors */}
            {isRecording && userRole === 'doctor' && (
              <div className="absolute top-2 left-2 flex items-center space-x-1 bg-red-600 text-white px-2 py-1 rounded text-xs">
                <div className="w-2 h-2 bg-white rounded-full animate-pulse"></div>
                <span>REC</span>
              </div>
            )}
            {/* Video stream info */}
            {localStreamRef.current && (
              <div className="absolute top-2 right-2 bg-green-600 text-white px-2 py-1 rounded text-xs">
                Stream: {localStreamRef.current.getVideoTracks().length} video, {localStreamRef.current.getAudioTracks().length} audio
              </div>
            )}
          </div>

          {/* Connection status and role indicator */}
          <div className="absolute top-4 left-4 space-y-2">
            {/* Connection status */}
            <div className="bg-black/50 backdrop-blur-sm rounded-lg px-4 py-2">
              <div className="flex items-center space-x-2 text-white">
                {connectionStatus === 'connected' ? (
                  <Wifi className="w-4 h-4 text-green-400" />
                ) : (
                  <WifiOff className="w-4 h-4 text-red-400" />
                )}
                <span className="text-sm font-medium capitalize">{connectionStatus}</span>
              </div>
            </div>
            
            {/* Role indicator */}
            <div className={`backdrop-blur-sm rounded-lg px-4 py-2 ${
              userRole === 'doctor' ? 'bg-blue-500/50' : 'bg-green-500/50'
            }`}>
              <div className="flex items-center space-x-2 text-white">
                <User className="w-4 h-4" />
                <span className="text-sm font-medium">
                  {userRole === 'doctor' ? '👨‍⚕️ Doctor' : '👤 Patient'}
                </span>
                {isLoggedIn && (
                  <span className="text-xs bg-green-500/30 px-2 py-1 rounded">
                    Logged In
                  </span>
                )}
              </div>
            </div>
          </div>

          {/* Participants info */}
          <div className="absolute top-4 left-1/2 transform -translate-x-1/2 bg-black/50 backdrop-blur-sm rounded-lg px-4 py-2">
            <div className="flex items-center space-x-2 text-white">
              <Users className="w-4 h-4" />
              <span className="text-sm font-medium">{participants.length} participants</span>
            </div>
          </div>

          {/* Meeting ID display */}
          <div className="absolute top-16 left-1/2 transform -translate-x-1/2 bg-black/50 backdrop-blur-sm rounded-lg px-4 py-2">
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

        {/* Control bar */}
        <div className="absolute bottom-0 left-0 right-0 bg-black/50 backdrop-blur-sm">
          <div className="flex items-center justify-center space-x-4 p-4">
            {/* Audio toggle */}
            <button
              onClick={toggleAudio}
              className={`p-3 rounded-full transition-colors duration-200 ${
                isAudioOn 
                  ? 'bg-white/20 hover:bg-white/30 text-white' 
                  : 'bg-red-600 hover:bg-red-700 text-white'
              }`}
              title={isAudioOn ? 'Mute microphone' : 'Unmute microphone'}
            >
              {isAudioOn ? <Mic className="w-6 h-6" /> : <MicOff className="w-6 h-6" />}
            </button>

            {/* Video toggle */}
            <button
              onClick={toggleVideo}
              className={`p-3 rounded-full transition-colors duration-200 ${
                isVideoOn 
                  ? 'bg-white/20 hover:bg-white/30 text-white' 
                  : 'bg-red-600 hover:bg-red-700 text-white'
              }`}
              title={isVideoOn ? 'Turn off camera' : 'Turn on camera'}
            >
              {isVideoOn ? <Video className="w-6 h-6" /> : <VideoOff className="w-6 h-6" />}
            </button>

            {/* Image Capture - Screenshot (Only for doctors) */}
            {userRole === 'doctor' && (
              <button
                onClick={() => captureScreenshot('screenshot')}
                className="p-3 rounded-full bg-white/20 hover:bg-white/30 text-white transition-colors duration-200"
                title="Capture screenshot"
              >
                <Camera className="w-6 h-6" />
              </button>
            )}

            {/* Image Capture - Selfie (Only for doctors) */}
            {userRole === 'doctor' && (
              <button
                onClick={() => captureScreenshot('selfie')}
                className="p-3 rounded-full bg-white/20 hover:bg-white/30 text-white transition-colors duration-200"
                title="Capture doctor selfie"
              >
                <User className="w-6 h-6" />
              </button>
            )}

            {/* Image Capture - Patient Image (Only for doctors) */}
            {userRole === 'doctor' && (
              <button
                onClick={() => captureScreenshot('patient_image')}
                className="p-3 rounded-full bg-white/20 hover:bg-white/30 text-white transition-colors duration-200"
                title="Capture patient image"
              >
                <Users className="w-6 h-6" />
              </button>
            )}

            {/* Dual Image Capture - Both Doctor and Patient (Only for doctors) */}
            {userRole === 'doctor' && (
              <button
                onClick={captureBothImages}
                className="p-3 rounded-full bg-blue-600 hover:bg-blue-700 text-white transition-colors duration-200"
                title="Capture both doctor and patient images"
              >
                <CameraIcon className="w-6 h-6" />
              </button>
            )}

            {/* Screen Recording toggle - Only show for doctors */}
            {userRole === 'doctor' && (
              <button
                onClick={toggleScreenRecording}
                className={`p-3 rounded-full transition-colors duration-200 ${
                  isRecording 
                    ? 'bg-red-600 hover:bg-red-700 text-white animate-pulse' 
                    : 'bg-white/20 hover:bg-white/30 text-white'
                }`}
                title={isRecording ? 'Stop recording' : 'Start screen recording'}
              >
                <Square className="w-6 h-6" />
              </button>
            )}

            {/* Force video button */}
            <button
              onClick={async () => {
                console.log('🔄 Force initializing video...');
                setVideoLoading(true);
                setVideoError(null);
                try {
                  // Force get user media directly
                  const stream = await navigator.mediaDevices.getUserMedia({
                    video: { 
                      width: { ideal: 1280 }, 
                      height: { ideal: 720 }, 
                      frameRate: { ideal: 30 } 
                    },
                    audio: { 
                      echoCancellation: true, 
                      noiseSuppression: true,
                      autoGainControl: true
                    }
                  });
                  
                  console.log('✅ Direct stream obtained:', stream);
                  
                  if (localVideoRef.current) {
                    localVideoRef.current.srcObject = stream;
                    localStreamRef.current = stream;
                    
                    // Force play
                    await localVideoRef.current.play();
                    console.log('✅ Video force played successfully');
                    setVideoLoading(false);
                  }
                } catch (error) {
                  console.error('❌ Error force initializing video:', error);
                  setVideoError('Failed to access camera');
                  setVideoLoading(false);
                }
              }}
              className="p-2 rounded-full bg-green-600 hover:bg-green-700 text-white"
              title="Force initialize video"
            >
              📹
            </button>

            {/* Test video button */}
            <button
              onClick={() => {
                console.log('🧪 Testing video element...');
                if (localVideoRef.current) {
                  // Create a simple test pattern
                  const canvas = document.createElement('canvas');
                  canvas.width = 320;
                  canvas.height = 240;
                  const ctx = canvas.getContext('2d');
                  
                  if (ctx) {
                    // Draw a test pattern
                    ctx.fillStyle = '#ff0000';
                    ctx.fillRect(0, 0, 160, 120);
                    ctx.fillStyle = '#00ff00';
                    ctx.fillRect(160, 0, 160, 120);
                    ctx.fillStyle = '#0000ff';
                    ctx.fillRect(0, 120, 160, 120);
                    ctx.fillStyle = '#ffff00';
                    ctx.fillRect(160, 120, 160, 120);
                    
                    // Add text
                    ctx.fillStyle = '#ffffff';
                    ctx.font = '20px Arial';
                    ctx.fillText('TEST VIDEO', 100, 130);
                    
                    // Convert to stream
                    const stream = canvas.captureStream(30);
                    localVideoRef.current.srcObject = stream;
                    localVideoRef.current.play();
                    console.log('✅ Test video pattern applied');
                  }
                }
              }}
              className="p-2 rounded-full bg-purple-600 hover:bg-purple-700 text-white"
              title="Test video element"
            >
              🧪
            </button>

            {/* Debug button */}
            <button
              onClick={() => {
                console.log('=== VIDEO DEBUG INFO ===');
                console.log('Local stream:', localStreamRef.current);
                console.log('Local video element:', localVideoRef.current);
                console.log('Local video srcObject:', localVideoRef.current?.srcObject);
                console.log('Local video readyState:', localVideoRef.current?.readyState);
                console.log('Local video paused:', localVideoRef.current?.paused);
                console.log('Local video muted:', localVideoRef.current?.muted);
                console.log('Remote video element:', remoteVideoRef.current);
                console.log('Remote video srcObject:', remoteVideoRef.current?.srcObject);
                console.log('Remote video readyState:', remoteVideoRef.current?.readyState);
                console.log('Has remote stream:', hasRemoteStream);
                console.log('Participants:', participants);
                console.log('Connection status:', connectionStatus);
                console.log('Video loading:', videoLoading);
                console.log('Video error:', videoError);
                
                if (localStreamRef.current) {
                  console.log('Local stream tracks:', localStreamRef.current.getTracks());
                  console.log('Local video tracks:', localStreamRef.current.getVideoTracks());
                  console.log('Local audio tracks:', localStreamRef.current.getAudioTracks());
                }
                
                if (webrtcServiceRef.current) {
                  console.log('WebRTC service local stream:', webrtcServiceRef.current.getLocalStream());
                }
                
                console.log('=== END DEBUG INFO ===');
              }}
              className="p-2 rounded-full bg-yellow-600 hover:bg-yellow-700 text-white"
              title="Debug video info"
            >
              🐛
            </button>

            {/* Screen share toggle */}
            <button
              onClick={toggleScreenShare}
              className={`p-3 rounded-full transition-colors duration-200 ${
                isScreenSharing 
                  ? 'bg-blue-600 hover:bg-blue-700 text-white' 
                  : 'bg-white/20 hover:bg-white/30 text-white'
              }`}
              title={isScreenSharing ? 'Stop sharing screen' : 'Share screen'}
            >
              {isScreenSharing ? <MonitorOff className="w-6 h-6" /> : <Monitor className="w-6 h-6" />}
            </button>

            {/* Share button */}
            <button
              onClick={shareMeetingLink}
              className="p-3 rounded-full bg-white/20 hover:bg-white/30 text-white transition-colors duration-200"
              title="Share meeting link"
            >
              <Share2 className="w-6 h-6" />
            </button>

            {/* Participants */}
            <button
              onClick={() => setShowParticipants(!showParticipants)}
              className="p-3 rounded-full bg-white/20 hover:bg-white/30 text-white transition-colors duration-200"
              title="Show participants"
            >
              <Users className="w-6 h-6" />
            </button>

            {/* Chat toggle */}
            <button
              onClick={() => setShowChat(!showChat)}
              className="p-3 rounded-full bg-white/20 hover:bg-white/30 text-white transition-colors duration-200"
              title="Open chat"
            >
              <MessageCircle className="w-6 h-6" />
            </button>

            {/* Settings */}
            <button
              onClick={() => setShowSettings(!showSettings)}
              className="p-3 rounded-full bg-white/20 hover:bg-white/30 text-white transition-colors duration-200"
              title="Settings"
            >
              <Settings className="w-6 h-6" />
            </button>

            {/* Fullscreen toggle */}
            <button
              onClick={toggleFullscreen}
              className="p-3 rounded-full bg-white/20 hover:bg-white/30 text-white transition-colors duration-200"
              title={isFullscreen ? 'Exit fullscreen' : 'Enter fullscreen'}
            >
              {isFullscreen ? <Minimize className="w-6 h-6" /> : <Maximize className="w-6 h-6" />}
            </button>

            {/* End call */}
            <button
              onClick={endCall}
              className="p-3 rounded-full bg-red-600 hover:bg-red-700 text-white transition-colors duration-200"
              title="End call"
            >
              <PhoneOff className="w-6 h-6" />
            </button>
          </div>
        </div>

        {/* Participants sidebar */}
        {showParticipants && (
          <div className="absolute right-0 top-0 bottom-0 w-80 bg-black/80 backdrop-blur-sm border-l border-white/20">
            <div className="h-full flex flex-col">
              <div className="p-4 border-b border-white/20">
                <h3 className="text-white font-semibold">Participants ({participants.length})</h3>
              </div>
              
              <div className="flex-1 overflow-y-auto p-4 space-y-3">
                {participants.map((participant) => (
                  <div key={participant.id} className="flex items-center space-x-3 text-white">
                    <div className="w-10 h-10 bg-gray-600 rounded-full flex items-center justify-center">
                      <User className="w-5 h-5" />
                    </div>
                    <div className="flex-1">
                      <div className="font-medium">{participant.name}</div>
                      <div className="text-sm text-gray-300 flex items-center space-x-2">
                        {participant.isVideoOn ? (
                          <Video className="w-3 h-3 text-green-400" />
                        ) : (
                          <VideoOff className="w-3 h-3 text-red-400" />
                        )}
                        {participant.isAudioOn ? (
                          <Mic className="w-3 h-3 text-green-400" />
                        ) : (
                          <MicOff className="w-3 h-3 text-red-400" />
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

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
                    <div className="text-sm text-gray-300">{message.from}</div>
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

      {/* Location Permission Popup */}
      <LocationPermissionPopup
        isVisible={isPopupVisible}
        onPermissionGranted={async () => {
          console.log('📍 Location permission granted');
          hidePermissionPopup();
          // Try to save location again now that permission is granted
          if (webrtcServiceRef.current && isVideoOn) {
            try {
              await webrtcServiceRef.current.saveLocationToBackend(userRole);
            } catch (error) {
              console.error('❌ Failed to save location after permission granted:', error);
            }
          }
        }}
        onPermissionDenied={() => {
          console.log('📍 Location permission denied');
          hidePermissionPopup();
        }}
        onClose={hidePermissionPopup}
        userRole={userRole}
      />
    </div>
  );
};

export default AdvancedVideoCall;
