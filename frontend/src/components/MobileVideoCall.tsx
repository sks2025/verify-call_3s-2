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
  Monitor,
  MonitorOff,
  ChevronUp,
  ChevronDown,
  RotateCcw,
  Volume2,
  VolumeX
} from 'lucide-react';
import { WebRTCService, WebRTCUtils, Participant, ChatMessage } from '../services/webrtc';
import LocationPermissionPopup from './LocationPermissionPopup';
import { useLocationPermission } from '../hooks/useLocationPermission';

interface MobileVideoCallProps {
  onMeetingEnd?: () => Promise<boolean>;
  initialMeetingId?: string;
  participantName?: string;
  userRole?: string;
  isLoggedIn?: boolean;
  claimId?: number | string; // Can be numeric ID or alphanumeric claim number
  autoJoin?: boolean;
}

const MobileVideoCall: React.FC<MobileVideoCallProps> = ({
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
  const [showControls, setShowControls] = useState(true);
  const [showChat, setShowChat] = useState(false);
  const [showParticipants, setShowParticipants] = useState(false);
  const [chatMessages, setChatMessages] = useState<any[]>([]);
  const [newMessage, setNewMessage] = useState('');
  const [connectionStatus, setConnectionStatus] = useState<'connected' | 'connecting' | 'disconnected'>('disconnected');
  const [error, setError] = useState<string | null>(null);
  const [orientation, setOrientation] = useState<'portrait' | 'landscape'>('portrait');

  // Refs for video elements and WebRTC
  const localVideoRef = useRef<HTMLVideoElement>(null);
  const remoteVideoRef = useRef<HTMLVideoElement>(null);
  const screenShareRef = useRef<HTMLVideoElement>(null);
  const webrtcServiceRef = useRef<WebRTCService | null>(null);
  const localStreamRef = useRef<MediaStream | null>(null);
  const screenStreamRef = useRef<MediaStream | null>(null);
  const controlsTimeoutRef = useRef<NodeJS.Timeout | null>(null);

  // Detect orientation changes
  useEffect(() => {
    const handleOrientationChange = () => {
      setOrientation(window.innerHeight > window.innerWidth ? 'portrait' : 'landscape');
    };

    handleOrientationChange();
    window.addEventListener('orientationchange', handleOrientationChange);
    window.addEventListener('resize', handleOrientationChange);

    return () => {
      window.removeEventListener('orientationchange', handleOrientationChange);
      window.removeEventListener('resize', handleOrientationChange);
    };
  }, []);

  // Auto-hide controls on mobile
  useEffect(() => {
    if (isInCall && showControls) {
      if (controlsTimeoutRef.current) {
        clearTimeout(controlsTimeoutRef.current);
      }
      
      controlsTimeoutRef.current = setTimeout(() => {
        setShowControls(false);
      }, 3000);
    }

    return () => {
      if (controlsTimeoutRef.current) {
        clearTimeout(controlsTimeoutRef.current);
      }
    };
  }, [isInCall, showControls]);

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
      if (remoteVideoRef.current) {
        remoteVideoRef.current.srcObject = stream;
      }
    });

    webrtcServiceRef.current.setOnConnectionStateChange((userId, state) => {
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
      joinMeeting(initialMeetingId);
    } else if (initialMeetingId && !autoJoin) {
      console.log('Auto-join disabled for meeting:', initialMeetingId);
      setMeetingId(initialMeetingId);
    }
  }, [initialMeetingId, autoJoin, isInCall, isWaiting]);

  // Initialize local stream
  const initializeLocalStream = useCallback(async () => {
    try {
      console.log('Requesting camera and microphone access...');
      
      // Request camera and microphone access directly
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
      
      console.log('Got local stream:', stream);
      localStreamRef.current = stream;
      
      // Set the stream to the local video element
      if (localVideoRef.current) {
        localVideoRef.current.srcObject = stream;
        console.log('Set local video srcObject');
        
        // Force video to play
        localVideoRef.current.play().then(() => {
          console.log('✅ Local video started playing');
        }).catch((error) => {
          console.error('❌ Error playing local video:', error);
        });
        
        // Add event listeners for debugging
        localVideoRef.current.onloadedmetadata = () => {
          console.log('📹 Local video metadata loaded');
        };
        
        localVideoRef.current.oncanplay = () => {
          console.log('📹 Local video can play');
        };
      }
      
      // Also set up the WebRTC service
      if (webrtcServiceRef.current) {
        await webrtcServiceRef.current.initializeLocalStream();
      }
      
      return stream;
    } catch (error) {
      console.error('Error initializing local stream:', error);
      setError('Unable to access camera and microphone. Please check permissions.');
      throw error;
    }
  }, []);

  // Start a new meeting
  const startMeeting = async () => {
    try {
      setIsWaiting(true);
      setError(null);
      
      await initializeLocalStream();
      
      if (webrtcServiceRef.current) {
        const newMeetingId = await webrtcServiceRef.current.startMeeting();
        setMeetingId(newMeetingId);
        
        // Simulate connection
        setTimeout(() => {
          setIsWaiting(false);
          setIsInCall(true);
          setConnectionStatus('connected');
          setParticipants([{
            id: webrtcServiceRef.current?.getUserId() || 'local',
            name: participantName,
            isVideoOn: true,
            isAudioOn: true
          }]);
        }, 2000);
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
      
      await initializeLocalStream();
      
      if (webrtcServiceRef.current) {
        await webrtcServiceRef.current.joinMeeting(meetingIdToJoin, participantName);
        setMeetingId(meetingIdToJoin);
        
        // Simulate connection
        setTimeout(() => {
          setIsWaiting(false);
          setIsInCall(true);
          setConnectionStatus('connected');
          setParticipants([
            { id: 'host', name: 'Host', isVideoOn: true, isAudioOn: true },
            { id: webrtcServiceRef.current?.getUserId() || 'local', name: participantName, isVideoOn: true, isAudioOn: true }
          ]);
        }, 2000);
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

  // End call - now waits for API confirmation
  const endCall = async () => {
    console.log('🎯 Mobile: End call button clicked - waiting for API confirmation...');
    
    // Call the onMeetingEnd callback first and wait for API response
    if (onMeetingEnd) {
      try {
        console.log('🎯 Mobile: Calling onMeetingEnd callback and waiting for API confirmation...');
        const apiSuccess = await onMeetingEnd(); // Wait for the API call to complete
        
        // Only end the call if API was successful
        if (apiSuccess) {
          console.log('✅ Mobile: API confirmed - now ending the call');
          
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
          
          console.log('✅ Mobile: Call successfully ended after API confirmation');
          
        } else {
          console.log('❌ Mobile: API failed - call will NOT be ended');
          // Don't end the call if API failed - user stays in the call
        }
        
      } catch (error) {
        console.error('❌ Mobile: Error in onMeetingEnd callback:', error);
        console.log('❌ Mobile: Call will NOT be ended due to API failure');
        // Don't end the call if API failed
      }
    } else {
      console.log('⚠️ Mobile: onMeetingEnd callback not provided - ending call immediately');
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

  // Send chat message
  const sendMessage = () => {
    if (newMessage.trim() && webrtcServiceRef.current) {
      webrtcServiceRef.current.sendChatMessage(newMessage);
      setNewMessage('');
    }
  };

  // Toggle controls visibility
  const toggleControls = () => {
    setShowControls(!showControls);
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
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 text-center max-w-sm w-full">
          <div className="text-red-500 text-5xl mb-3">⚠️</div>
          <h3 className="text-lg font-semibold text-white mb-3">Camera/Microphone Error</h3>
          <p className="text-white/90 mb-4 whitespace-pre-line text-left bg-black/30 p-3 rounded-lg text-xs">
            {error}
          </p>
          <div className="flex flex-col gap-2">
            <button
              onClick={() => {
                setError(null);
                window.location.reload();
              }}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors text-sm font-medium"
            >
              🔄 Refresh Page
            </button>
            <button
              onClick={() => setError(null)}
              className="px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition-colors text-sm font-medium"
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
      <div className="min-h-screen bg-gradient-to-br from-blue-900 via-purple-900 to-indigo-900 flex items-center justify-center p-4">
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 text-center max-w-sm w-full">
          <div className="animate-spin rounded-full h-12 w-12 border-4 border-white/30 border-t-white mx-auto mb-4"></div>
          <h2 className="text-lg font-bold text-white mb-2">
            {meetingId ? 'Joining Meeting...' : 'Starting Meeting...'}
          </h2>
          <p className="text-white/70 mb-4 text-sm">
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
      <div className="min-h-screen bg-gradient-to-br from-blue-900 via-purple-900 to-indigo-900 flex items-center justify-center p-4">
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 text-center max-w-sm w-full">
          <div className="mb-6">
            <div className="w-16 h-16 bg-white/20 rounded-full flex items-center justify-center mx-auto mb-4">
              <Video className="w-8 h-8 text-white" />
            </div>
            <h1 className="text-2xl font-bold text-white mb-2">Video Call</h1>
            <p className="text-white/70 text-sm">Start or join a video meeting</p>
          </div>

          <div className="space-y-3">
            <button
              onClick={startMeeting}
              className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 px-4 rounded-xl transition-colors duration-200 flex items-center justify-center space-x-2 text-sm"
            >
              <Video className="w-4 h-4" />
              <span>Start New Meeting</span>
            </button>

            <div className="relative">
              <input
                type="text"
                placeholder="Enter Meeting ID"
                className="w-full bg-white/20 border border-white/30 rounded-xl px-3 py-3 text-white placeholder-white/50 focus:outline-none focus:ring-2 focus:ring-blue-500 text-sm"
                onChange={(e) => setMeetingId(e.target.value)}
                value={meetingId}
              />
            </div>

            <button
              onClick={() => joinMeeting(meetingId)}
              disabled={!meetingId}
              className="w-full bg-green-600 hover:bg-green-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white font-semibold py-3 px-4 rounded-xl transition-colors duration-200 flex items-center justify-center space-x-2 text-sm"
            >
              <Users className="w-4 h-4" />
              <span>Join Meeting</span>
            </button>
          </div>

          <div className="mt-6 text-xs text-white/50">
            <p>Your video and audio will be shared with other participants</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-black relative overflow-hidden">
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
            <video
              ref={remoteVideoRef}
              autoPlay
              playsInline
              className="w-full h-full object-cover"
            />
          )}
          
          {/* Local video overlay - responsive positioning */}
          <div className={`absolute ${orientation === 'landscape' ? 'top-4 right-4 w-48 h-36' : 'top-4 right-4 w-32 h-24'} bg-gray-800 rounded-lg overflow-hidden shadow-2xl`}>
            <video
              ref={localVideoRef}
              autoPlay
              playsInline
              muted
              className="w-full h-full object-cover"
            />
            {!isVideoOn && (
              <div className="absolute inset-0 bg-gray-800 flex items-center justify-center">
                <VideoOff className="w-4 h-4 text-white" />
              </div>
            )}
          </div>

          {/* Connection status and role indicator */}
          <div className="absolute top-4 left-4 space-y-1">
            {/* Connection status */}
            <div className="bg-black/50 backdrop-blur-sm rounded-lg px-3 py-1">
              <div className="flex items-center space-x-1 text-white">
                <div className={`w-2 h-2 rounded-full ${connectionStatus === 'connected' ? 'bg-green-400' : 'bg-red-400'}`}></div>
                <span className="text-xs font-medium capitalize">{connectionStatus}</span>
              </div>
            </div>
            
            {/* Role indicator */}
            <div className={`backdrop-blur-sm rounded-lg px-3 py-1 ${
              userRole === 'doctor' ? 'bg-blue-500/50' : 'bg-green-500/50'
            }`}>
              <div className="flex items-center space-x-1 text-white">
                <span className="text-xs font-medium">
                  {userRole === 'doctor' ? '👨‍⚕️' : '👤'}
                </span>
                <span className="text-xs font-medium">
                  {userRole === 'doctor' ? 'Doctor' : 'Patient'}
                </span>
                {isLoggedIn && (
                  <span className="text-xs bg-green-500/30 px-1 py-0.5 rounded">
                    ✓
                  </span>
                )}
              </div>
            </div>
          </div>

          {/* Participants count */}
          <div className="absolute top-4 left-1/2 transform -translate-x-1/2 bg-black/50 backdrop-blur-sm rounded-lg px-3 py-1">
            <div className="flex items-center space-x-1 text-white">
              <Users className="w-3 h-3" />
              <span className="text-xs font-medium">{participants.length}</span>
            </div>
          </div>

          {/* Meeting ID - only show in landscape */}
          {orientation === 'landscape' && (
            <div className="absolute top-12 left-1/2 transform -translate-x-1/2 bg-black/50 backdrop-blur-sm rounded-lg px-3 py-1">
              <div className="flex items-center space-x-1 text-white">
                <span className="text-xs font-medium">ID: {meetingId}</span>
                <button
                  onClick={copyMeetingLink}
                  className="text-blue-400 hover:text-blue-300"
                >
                  <Copy className="w-3 h-3" />
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Tap to show controls */}
        <div 
          className="absolute inset-0 z-10"
          onClick={toggleControls}
        />

        {/* Mobile control bar */}
        {showControls && (
          <div className="absolute bottom-0 left-0 right-0 bg-black/70 backdrop-blur-sm z-20">
            {/* Primary controls */}
            <div className="flex items-center justify-center space-x-6 p-4">
              {/* Audio toggle */}
              <button
                onClick={toggleAudio}
                className={`p-3 rounded-full transition-colors duration-200 ${
                  isAudioOn 
                    ? 'bg-white/20 hover:bg-white/30 text-white' 
                    : 'bg-red-600 hover:bg-red-700 text-white'
                }`}
              >
                {isAudioOn ? <Mic className="w-5 h-5" /> : <MicOff className="w-5 h-5" />}
              </button>

              {/* Video toggle */}
              <button
                onClick={toggleVideo}
                className={`p-3 rounded-full transition-colors duration-200 ${
                  isVideoOn 
                    ? 'bg-white/20 hover:bg-white/30 text-white' 
                    : 'bg-red-600 hover:bg-red-700 text-white'
                }`}
              >
                {isVideoOn ? <Video className="w-5 h-5" /> : <VideoOff className="w-5 h-5" />}
              </button>

              {/* End call */}
              <button
                onClick={endCall}
                className="p-3 rounded-full bg-red-600 hover:bg-red-700 text-white transition-colors duration-200"
              >
                <PhoneOff className="w-5 h-5" />
              </button>
            </div>

            {/* Secondary controls */}
            <div className="flex items-center justify-center space-x-4 pb-4">
              {/* Share button */}
              <button
                onClick={shareMeetingLink}
                className="p-2 rounded-full bg-white/20 hover:bg-white/30 text-white transition-colors duration-200"
              >
                <Share2 className="w-4 h-4" />
              </button>

              {/* Screen share */}
              <button
                onClick={toggleScreenShare}
                className={`p-2 rounded-full transition-colors duration-200 ${
                  isScreenSharing 
                    ? 'bg-blue-600 hover:bg-blue-700 text-white' 
                    : 'bg-white/20 hover:bg-white/30 text-white'
                }`}
              >
                {isScreenSharing ? <MonitorOff className="w-4 h-4" /> : <Monitor className="w-4 h-4" />}
              </button>

              {/* Participants */}
              <button
                onClick={() => setShowParticipants(!showParticipants)}
                className="p-2 rounded-full bg-white/20 hover:bg-white/30 text-white transition-colors duration-200"
              >
                <Users className="w-4 h-4" />
              </button>

              {/* Chat */}
              <button
                onClick={() => setShowChat(!showChat)}
                className="p-2 rounded-full bg-white/20 hover:bg-white/30 text-white transition-colors duration-200"
              >
                <MessageCircle className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}

        {/* Mobile participants modal */}
        {showParticipants && (
          <div className="absolute inset-0 bg-black/80 backdrop-blur-sm z-30">
            <div className="h-full flex flex-col">
              <div className="p-4 border-b border-white/20">
                <div className="flex items-center justify-between">
                  <h3 className="text-white font-semibold">Participants ({participants.length})</h3>
                  <button
                    onClick={() => setShowParticipants(false)}
                    className="text-white/70 hover:text-white"
                  >
                    <ChevronDown className="w-5 h-5" />
                  </button>
                </div>
              </div>
              
              <div className="flex-1 overflow-y-auto p-4 space-y-3">
                {participants.map((participant) => (
                  <div key={participant.id} className="flex items-center space-x-3 text-white">
                    <div className="w-10 h-10 bg-gray-600 rounded-full flex items-center justify-center">
                      <Users className="w-5 h-5" />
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

        {/* Mobile chat modal */}
        {showChat && (
          <div className="absolute inset-0 bg-black/80 backdrop-blur-sm z-30">
            <div className="h-full flex flex-col">
              <div className="p-4 border-b border-white/20">
                <div className="flex items-center justify-between">
                  <h3 className="text-white font-semibold">Chat</h3>
                  <button
                    onClick={() => setShowChat(false)}
                    className="text-white/70 hover:text-white"
                  >
                    <ChevronDown className="w-5 h-5" />
                  </button>
                </div>
              </div>
              
              <div className="flex-1 overflow-y-auto p-4 space-y-3">
                {chatMessages.map((message) => (
                  <div key={message.id} className="text-white">
                    <div className="text-sm text-gray-300">{message.from}</div>
                    <div className="bg-white/20 rounded-lg p-2 mt-1 text-sm">{message.message}</div>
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
                    className="flex-1 bg-white/20 border border-white/30 rounded-lg px-3 py-2 text-white placeholder-white/50 focus:outline-none focus:ring-2 focus:ring-blue-500 text-sm"
                    onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
                  />
                  <button
                    onClick={sendMessage}
                    className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition-colors duration-200 text-sm"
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

export default MobileVideoCall;
