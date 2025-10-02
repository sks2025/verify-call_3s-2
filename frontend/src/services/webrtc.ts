// WebRTC Service for Video Calling
export interface WebRTCConfig {
  iceServers: RTCIceServer[];
}

export interface Participant {
  id: string;
  name: string;
  isVideoOn: boolean;
  isAudioOn: boolean;
  stream?: MediaStream;
}

export interface SignalingMessage {
  type: 'offer' | 'answer' | 'ice-candidate' | 'join' | 'leave' | 'participant-update' | 'chat-message';
  data: any;
  from: string;
  to?: string;
  meetingId: string;
}

export interface ChatMessage {
  id: string;
  from: string;
  message: string;
  timestamp: Date;
  type: 'text' | 'system';
}

export interface VideoSaveProgress {
  stage: 'processing' | 'converting' | 'uploading' | 'completed' | 'error';
  progress: number; // 0-100
  message: string;
}

export class WebRTCService {
  private peerConnections: Map<string, RTCPeerConnection> = new Map();
  private localStream: MediaStream | null = null;
  private participants: Map<string, Participant> = new Map();
  private meetingId: string = '';
  private userId: string = '';
  private claimId?: number | string; // Can be numeric ID or alphanumeric claim number
  private signalingSocket: WebSocket | null = null;
  private chatMessages: ChatMessage[] = [];
  private onParticipantUpdate?: (participants: Participant[]) => void;
  private onRemoteStream?: (userId: string, stream: MediaStream) => void;
  private onConnectionStateChange?: (userId: string, state: string) => void;
  private onChatMessage?: (message: ChatMessage) => void;
  private onMeetingInfo?: (data: any) => void;
  private onVideoSaveProgress?: (progress: VideoSaveProgress) => void;
  private mediaRecorder: MediaRecorder | null = null;
  private recordedChunks: Blob[] = [];
  private isRecording: boolean = false;

  private rtcConfig: WebRTCConfig = {
    iceServers: [
      { urls: 'stun:stun.l.google.com:19302' },
      { urls: 'stun:stun1.l.google.com:19302' },
      { urls: 'stun:stun2.l.google.com:19302' },
      { urls: 'stun:stun3.l.google.com:19302' },
      { urls: 'stun:stun4.l.google.com:19302' }
    ]
  };

  constructor(claimId?: number | string) {
    this.userId = this.generateUserId();
    this.claimId = claimId;
  }

  private generateUserId(): string {
    return 'user_' + Math.random().toString(36).substring(2, 15);
  }

  private generateMeetingId(): string {
    return 'meeting_' + Math.random().toString(36).substring(2, 15);
  }

  // Initialize local media stream
  async initializeLocalStream(constraints: MediaStreamConstraints = {
    video: { width: 1280, height: 720, frameRate: 30 },
    audio: { echoCancellation: true, noiseSuppression: true }
  }): Promise<MediaStream> {
    try {
      // Stop any existing local stream tracks first to avoid "device in use" error
      if (this.localStream) {
        console.log('🛑 Stopping existing local stream tracks...');
        this.localStream.getTracks().forEach(track => {
          track.stop();
          console.log(`🛑 Stopped ${track.kind} track`);
        });
        this.localStream = null;
      }

      console.log('📹 Requesting media devices with constraints:', constraints);
      this.localStream = await navigator.mediaDevices.getUserMedia(constraints);
      console.log('✅ Successfully obtained media stream');
      return this.localStream;
    } catch (error: any) {
      console.error('❌ Error accessing media devices:', error);
      console.error('Error name:', error.name);
      console.error('Error message:', error.message);
      
      // Handle specific error types with helpful messages
      if (error.name === 'NotReadableError') {
        throw new Error(
          '📹 Camera/Microphone is being used by another application or browser tab.\n\n' +
          '✅ To fix this:\n' +
          '1. Close other apps using camera (Zoom, Teams, Skype, etc.)\n' +
          '2. Close other browser tabs with video calls\n' +
          '3. Restart your browser if the issue persists'
        );
      } else if (error.name === 'NotAllowedError' || error.name === 'PermissionDeniedError') {
        throw new Error(
          '🚫 Camera/Microphone access denied.\n\n' +
          '✅ To fix this:\n' +
          '1. Click the camera icon (🎥) in your address bar\n' +
          '2. Select "Allow" for camera and microphone\n' +
          '3. Refresh the page'
        );
      } else if (error.name === 'NotFoundError' || error.name === 'DevicesNotFoundError') {
        throw new Error(
          '📷 No camera or microphone found.\n\n' +
          '✅ Please ensure:\n' +
          '1. A camera and microphone are connected\n' +
          '2. Drivers are properly installed\n' +
          '3. Devices are not disabled in system settings'
        );
      } else if (error.name === 'OverconstrainedError' || error.name === 'ConstraintNotSatisfiedError') {
        // Try with fallback constraints
        console.log('⚠️ Constraints too strict, trying with fallback...');
        try {
          const fallbackConstraints: MediaStreamConstraints = {
            video: { width: 640, height: 480 },
            audio: true
          };
          console.log('📹 Retrying with fallback constraints:', fallbackConstraints);
          this.localStream = await navigator.mediaDevices.getUserMedia(fallbackConstraints);
          console.log('✅ Successfully obtained media stream with fallback constraints');
          return this.localStream;
        } catch (fallbackError) {
          console.error('❌ Fallback also failed:', fallbackError);
          throw new Error(
            '⚙️ Your camera/microphone does not meet the required specifications.\n\n' +
            'Please try a different device or check device settings.'
          );
        }
      } else {
        throw new Error(
          `Unable to access camera and microphone.\n\n` +
          `Error: ${error.message}\n\n` +
          `Please check your device permissions and try again.`
        );
      }
    }
  }

  // Connect to signaling server
  connectToSignalingServer(serverUrl: string): Promise<void> {
    return new Promise((resolve, reject) => {
      try {
        // Close existing connection if any
        if (this.signalingSocket) {
          this.signalingSocket.close();
          this.signalingSocket = null;
        }
        
        console.log('Connecting to signaling server:', serverUrl);
        console.log('WebSocket URL:', serverUrl);
        console.log('WebSocket protocol:', window.location.protocol);
        console.log('WebSocket host:', window.location.host);
        
        this.signalingSocket = new WebSocket(serverUrl);
        console.log('WebSocket created, state:', this.signalingSocket.readyState);
        console.log('WebSocket readyState values:', {
          CONNECTING: WebSocket.CONNECTING,
          OPEN: WebSocket.OPEN,
          CLOSING: WebSocket.CLOSING,
          CLOSED: WebSocket.CLOSED
        });
        
        this.signalingSocket.onopen = () => {
          console.log('✅ Connected to signaling server');
          console.log('🔗 WebSocket state:', this.signalingSocket?.readyState);
          console.log('🌐 WebSocket URL:', serverUrl);
          resolve();
        };

        this.signalingSocket.onmessage = (event) => {
          try {
            const message = JSON.parse(event.data);
            console.log('📨 Received signaling message:', message);
            this.handleSignalingMessage(message);
          } catch (error) {
            console.error('Error parsing signaling message:', error);
          }
        };

        this.signalingSocket.onclose = (event) => {
          console.log('❌ Disconnected from signaling server:', event.code, event.reason);
        };

        this.signalingSocket.onerror = (error) => {
          console.error('❌ Signaling server error:', error);
          console.error('❌ WebSocket state:', this.signalingSocket?.readyState);
          console.error('❌ WebSocket URL:', serverUrl);
          console.error('❌ Error type:', error.type);
          console.error('❌ Error target:', error.target);
          console.error('❌ Error currentTarget:', error.currentTarget);
          reject(error);
        };
        
        // Add timeout for connection
        setTimeout(() => {
          if (this.signalingSocket && this.signalingSocket.readyState === WebSocket.CONNECTING) {
            console.error('❌ WebSocket connection timeout');
            this.signalingSocket.close();
            reject(new Error('WebSocket connection timeout'));
          }
        }, 5000); // 5 second timeout
        
      } catch (error) {
        console.error('❌ Error creating WebSocket connection:', error);
        reject(error);
      }
    });
  }

  // Send signaling message
  private sendSignalingMessage(message: SignalingMessage): void {
    if (this.signalingSocket && this.signalingSocket.readyState === WebSocket.OPEN) {
      console.log('📤 Sending signaling message:', message);
      this.signalingSocket.send(JSON.stringify(message));
    } else {
      console.error('❌ Cannot send message - WebSocket not connected. State:', this.signalingSocket?.readyState);
    }
  }

  // Handle incoming signaling messages
  private async handleSignalingMessage(message: any): Promise<void> {
    const { type, data, from } = message;

    console.log(`🔄 Handling message type: ${type}`, message);

    switch (type) {
      case 'welcome':
        console.log('🎉 Welcome message received:', message.message);
        break;
      case 'participant-joined':
        console.log('👋 Participant joined:', message.user_id);
        await this.handleParticipantJoin(message.user_id, message.data || {});
        break;
      case 'participant-left':
        console.log('👋 Participant left:', message.user_id);
        await this.handleParticipantLeave(message.user_id);
        break;
      case 'join':
        await this.handleParticipantJoin(from, data);
        break;
      case 'leave':
        await this.handleParticipantLeave(from);
        break;
      case 'offer':
        await this.handleOffer(from, data);
        break;
      case 'answer':
        await this.handleAnswer(from, data);
        break;
      case 'ice-candidate':
        await this.handleIceCandidate(from, data);
        break;
      case 'participant-update':
        this.handleParticipantUpdate(from, data);
        break;
      case 'chat-message':
        await this.handleChatMessage(from, data);
        break;
      case 'echo':
        console.log('📨 Echo message received:', message.original);
        break;
      case 'meeting_info':
        console.log('📋 Meeting info received:', data);
        await this.handleMeetingInfo(data);
        break;
      default:
        console.log('❓ Unknown message type:', type, message);
    }
  }

  // Create peer connection for a participant
  private async createPeerConnection(userId: string): Promise<RTCPeerConnection> {
    const peerConnection = new RTCPeerConnection(this.rtcConfig);

    // Add local stream tracks
    if (this.localStream) {
      console.log(`📹 Adding local stream to peer connection for ${userId}`);
      this.localStream.getTracks().forEach(track => {
        console.log(`📹 Adding track: ${track.kind}`, track);
        peerConnection.addTrack(track, this.localStream!);
      });
    } else {
      console.log(`⚠️ No local stream available for peer connection with ${userId}`);
    }

    // Handle remote stream
    peerConnection.ontrack = (event) => {
      console.log(`📹 Received remote stream from ${userId}`, event);
      const remoteStream = event.streams[0];
      if (remoteStream) {
        console.log(`📹 Remote stream tracks:`, remoteStream.getTracks());
        if (this.onRemoteStream) {
          this.onRemoteStream(userId, remoteStream);
        }
      } else {
        console.log(`⚠️ No remote stream received from ${userId}`);
      }
    };

    // Handle ICE candidates
        peerConnection.onicecandidate = (event) => {
          if (event.candidate) {
            console.log(`📤 Sending ICE candidate to ${userId}`);
            this.sendSignalingMessage({
              type: 'ice-candidate',
              data: event.candidate,
              from: this.userId,
              to: userId,
              meetingId: this.meetingId
            });
          }
        };

    // Handle connection state changes
    peerConnection.onconnectionstatechange = () => {
      if (this.onConnectionStateChange) {
        this.onConnectionStateChange(userId, peerConnection.connectionState);
      }
    };

    this.peerConnections.set(userId, peerConnection);
    return peerConnection;
  }

  // Handle participant joining
  private async handleParticipantJoin(userId: string, participantData: any): Promise<void> {
    if (userId === this.userId) return;

    console.log(`👋 Handling participant join: ${userId}`, participantData);

    const participant: Participant = {
      id: userId,
      name: participantData.name || `User ${userId}`,
      isVideoOn: participantData.isVideoOn || true,
      isAudioOn: participantData.isAudioOn || true
    };

    this.participants.set(userId, participant);

    // Create peer connection and send offer
    console.log(`🔗 Creating peer connection for ${userId}`);
    const peerConnection = await this.createPeerConnection(userId);
    
    console.log(`📤 Creating offer for ${userId}`);
    const offer = await peerConnection.createOffer();
    await peerConnection.setLocalDescription(offer);

    console.log(`📤 Sending offer to ${userId}`, offer);
    this.sendSignalingMessage({
      type: 'offer',
      data: offer,
      from: this.userId,
      to: userId,
      meetingId: this.meetingId
    });

    this.notifyParticipantUpdate();
  }

  // Handle participant leaving
  private async handleParticipantLeave(userId: string): Promise<void> {
    const peerConnection = this.peerConnections.get(userId);
    if (peerConnection) {
      peerConnection.close();
      this.peerConnections.delete(userId);
    }

    this.participants.delete(userId);
    this.notifyParticipantUpdate();
  }

  // Handle incoming offer
  private async handleOffer(from: string, offer: RTCSessionDescriptionInit): Promise<void> {
    console.log(`📥 Received offer from ${from}`);
    
    const peerConnection = await this.createPeerConnection(from);
    
    try {
      // Check if we can set remote description
      if (peerConnection.signalingState === 'stable' || peerConnection.signalingState === 'have-local-offer') {
        await peerConnection.setRemoteDescription(offer);
        const answer = await peerConnection.createAnswer();
        await peerConnection.setLocalDescription(answer);

        this.sendSignalingMessage({
          type: 'answer',
          data: answer,
          from: this.userId,
          to: from,
          meetingId: this.meetingId
        });
      } else {
        console.log(`⚠️ Cannot handle offer in state: ${peerConnection.signalingState}`);
      }
    } catch (error) {
      console.error('❌ Error handling offer:', error);
    }
  }

  // Handle incoming answer
  private async handleAnswer(from: string, answer: RTCSessionDescriptionInit): Promise<void> {
    console.log(`📥 Received answer from ${from}`);
    
    const peerConnection = this.peerConnections.get(from);
    if (peerConnection) {
      try {
        // Check if we can set remote description
        if (peerConnection.signalingState === 'have-local-offer' || peerConnection.signalingState === 'have-remote-pranswer') {
          await peerConnection.setRemoteDescription(answer);
        } else {
          console.log(`⚠️ Cannot handle answer in state: ${peerConnection.signalingState}`);
        }
      } catch (error) {
        console.error('❌ Error handling answer:', error);
      }
    }
  }

  // Handle ICE candidate
  private async handleIceCandidate(from: string, candidate: RTCIceCandidateInit): Promise<void> {
    console.log(`📥 Received ICE candidate from ${from}`);
    
    const peerConnection = this.peerConnections.get(from);
    if (peerConnection) {
      try {
        // Only add ICE candidate if connection is in the right state
        if (peerConnection.remoteDescription) {
          await peerConnection.addIceCandidate(candidate);
        } else {
          console.log(`⚠️ Cannot add ICE candidate - no remote description yet`);
        }
      } catch (error) {
        console.error('❌ Error handling ICE candidate:', error);
      }
    }
  }

  // Handle participant update
  private handleParticipantUpdate(from: string, data: any): void {
    const participant = this.participants.get(from);
    if (participant) {
      participant.isVideoOn = data.isVideoOn;
      participant.isAudioOn = data.isAudioOn;
      this.notifyParticipantUpdate();
    }
  }

  // Notify participant updates
  private notifyParticipantUpdate(): void {
    if (this.onParticipantUpdate) {
      this.onParticipantUpdate(Array.from(this.participants.values()));
    }
  }

  // Handle chat message
  private async handleChatMessage(from: string, data: any): Promise<void> {
    console.log(`💬 Received chat message from ${from}:`, data);
    
    const chatMessage: ChatMessage = {
      id: data.id || Date.now().toString(),
      from: from,
      message: data.message,
      timestamp: new Date(data.timestamp || Date.now()),
      type: 'text'
    };
    
    this.chatMessages.push(chatMessage);
    
    if (this.onChatMessage) {
      this.onChatMessage(chatMessage);
    }
  }

  // Handle meeting info message
  private async handleMeetingInfo(data: any): Promise<void> {
    console.log('📋 Processing meeting info:', data);
    
    if (data.participants && Array.isArray(data.participants)) {
      console.log(`👥 Found ${data.participants.length} existing participants`);
      
      // Handle existing participants
      for (const participant of data.participants) {
        if (participant.user_id !== this.userId) {
          console.log(`👋 Found existing participant: ${participant.user_id}`);
          await this.handleParticipantJoin(participant.user_id, participant);
        }
      }
    }
    
    // Notify that meeting info has been processed
    if (this.onMeetingInfo) {
      this.onMeetingInfo(data);
    }
  }

  // Send chat message
  public sendChatMessage(message: string): void {
    if (!this.signalingSocket || this.signalingSocket.readyState !== WebSocket.OPEN) {
      console.error('❌ Cannot send chat message - WebSocket not connected');
      return;
    }

    const chatMessage: ChatMessage = {
      id: Date.now().toString(),
      from: this.userId,
      message: message,
      timestamp: new Date(),
      type: 'text'
    };

    this.chatMessages.push(chatMessage);

    this.sendSignalingMessage({
      type: 'chat-message',
      data: {
        id: chatMessage.id,
        message: message,
        timestamp: chatMessage.timestamp.toISOString()
      },
      from: this.userId,
      meetingId: this.meetingId
    });

    // Notify local UI
    if (this.onChatMessage) {
      this.onChatMessage(chatMessage);
    }
  }

  // Get chat messages
  public getChatMessages(): ChatMessage[] {
    return [...this.chatMessages];
  }

  // Set chat message callback
  public setOnChatMessage(callback: (message: ChatMessage) => void): void {
    this.onChatMessage = callback;
  }

  // Set meeting info callback
  public setOnMeetingInfo(callback: (data: any) => void): void {
    this.onMeetingInfo = callback;
  }

  // Get local stream for debugging
  public getLocalStream(): MediaStream | null {
    return this.localStream;
  }

  // Screen Recording Methods
  public async startScreenRecording(): Promise<void> {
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
      this.mediaRecorder = new MediaRecorder(screenStream, {
        mimeType: 'video/webm;codecs=vp9'
      });

      this.recordedChunks = [];

      this.mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          this.recordedChunks.push(event.data);
        }
      };

      this.mediaRecorder.onstop = () => {
        console.log('🎥 Screen recording stopped');
        this.processRecording();
      };

      this.mediaRecorder.start(1000); // Record in 1-second chunks
      this.isRecording = true;
      
      console.log('✅ Screen recording started');
      
    } catch (error) {
      console.error('❌ Error starting screen recording:', error);
      throw error;
    }
  }

  public stopScreenRecording(): void {
    if (this.mediaRecorder && this.isRecording) {
      console.log('🛑 Stopping screen recording...');
      this.mediaRecorder.stop();
      this.isRecording = false;
    }
  }

  public isScreenRecording(): boolean {
    return this.isRecording;
  }

  private async processRecording(): Promise<void> {
    if (this.recordedChunks.length === 0) {
      console.log('⚠️ No recording data to process');
      return;
    }

    try {
      console.log('🔄 Processing recording...');
      
      // Notify progress: Processing started
      this.onVideoSaveProgress?.({
        stage: 'processing',
        progress: 10,
        message: 'Processing video data...'
      });
      
      // Create blob from recorded chunks
      const blob = new Blob(this.recordedChunks, { type: 'video/webm' });
      
      // Notify progress: Blob created
      this.onVideoSaveProgress?.({
        stage: 'converting',
        progress: 30,
        message: 'Converting video format...'
      });
      
      // Convert to base64
      const base64Data = await this.blobToBase64(blob);
      
      // Notify progress: Conversion complete
      this.onVideoSaveProgress?.({
        stage: 'uploading',
        progress: 60,
        message: 'Uploading video to server...'
      });
      
      // Calculate duration (approximate)
      const duration = this.recordedChunks.length; // Rough estimate in seconds
      
      // Save to backend
      await this.saveRecordingToBackend(base64Data, duration, blob.size, this.claimId);
      
      // Notify progress: Complete
      this.onVideoSaveProgress?.({
        stage: 'completed',
        progress: 100,
        message: 'Video saved successfully!'
      });
      
      console.log('✅ Recording processed and saved');
      
    } catch (error) {
      console.error('❌ Error processing recording:', error);
      
      // Notify progress: Error
      this.onVideoSaveProgress?.({
        stage: 'error',
        progress: 0,
        message: 'Failed to save video. Please try again.'
      });
    }
  }

  private blobToBase64(blob: Blob): Promise<string> {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => {
        const base64 = reader.result as string;
        // Remove data URL prefix
        const base64Data = base64.split(',')[1];
        resolve(base64Data);
      };
      reader.onerror = reject;
      reader.readAsDataURL(blob);
    });
  }

  private async saveRecordingToBackend(base64Data: string, duration: number, fileSize: number, claimId?: number | string): Promise<void> {
    try {
      const recordingData = {
        meeting_id: this.meetingId,
        claim_id: claimId || null,
        user_id: this.userId,
        user_name: `User ${this.userId}`,
        video_data: base64Data,
        video_format: 'webm',
        duration_seconds: duration,
        recording_type: 'screen'
      };

      console.log('💾 Saving recording to backend...', {
        meetingId: this.meetingId,
        userId: this.userId,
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
  }

  // Start a new meeting
  async startMeeting(meetingName?: string): Promise<string> {
    this.meetingId = this.generateMeetingId();
    
    console.log(`🚀 Starting meeting: ${this.meetingId}`);
    
    // Connect to the WebSocket signaling server
    const wsUrl = `ws://localhost:5000/api/webrtc/ws/${this.meetingId}/${this.userId}`;
    await this.connectToSignalingServer(wsUrl);
    
    // Send join message as the host
    this.sendSignalingMessage({
      type: 'join',
      data: {
        name: meetingName || `Host ${this.userId}`,
        isVideoOn: true,
        isAudioOn: true
      },
      from: this.userId,
      meetingId: this.meetingId
    });
    
    return this.meetingId;
  }

  // Join an existing meeting
  async joinMeeting(meetingId: string, participantName?: string): Promise<void> {
    this.meetingId = meetingId;
    
    console.log(`🔗 Joining meeting: ${meetingId}`);
    
    // Check if already connected to the same meeting
    if (this.signalingSocket && this.signalingSocket.readyState === WebSocket.OPEN && this.meetingId === meetingId) {
      console.log('Already connected to this meeting');
      return;
    }
    
    // Connect to the WebSocket signaling server
    const wsUrl = `ws://localhost:5000/api/webrtc/ws/${meetingId}/${this.userId}`;
    await this.connectToSignalingServer(wsUrl);
    
    // Send join message to signaling server
    this.sendSignalingMessage({
      type: 'join',
      data: {
        name: participantName || `User ${this.userId}`,
        isVideoOn: true,
        isAudioOn: true
      },
      from: this.userId,
      meetingId: this.meetingId
    });
  }

  // Toggle video
  toggleVideo(): boolean {
    if (this.localStream) {
      const videoTrack = this.localStream.getVideoTracks()[0];
      if (videoTrack) {
        videoTrack.enabled = !videoTrack.enabled;
        
        // Notify other participants
        this.sendSignalingMessage({
          type: 'participant-update',
          data: { isVideoOn: videoTrack.enabled },
          from: this.userId,
          meetingId: this.meetingId
        });
        
        return videoTrack.enabled;
      }
    }
    return false;
  }

  // Toggle audio
  toggleAudio(): boolean {
    if (this.localStream) {
      const audioTrack = this.localStream.getAudioTracks()[0];
      if (audioTrack) {
        audioTrack.enabled = !audioTrack.enabled;
        
        // Notify other participants
        this.sendSignalingMessage({
          type: 'participant-update',
          data: { isAudioOn: audioTrack.enabled },
          from: this.userId,
          meetingId: this.meetingId
        });
        
        return audioTrack.enabled;
      }
    }
    return false;
  }


  // Get participants
  getParticipants(): Participant[] {
    return Array.from(this.participants.values());
  }

  // Get meeting ID
  getMeetingId(): string {
    return this.meetingId;
  }

  // Get user ID
  getUserId(): string {
    return this.userId;
  }

  // Set event handlers
  setOnParticipantUpdate(callback: (participants: Participant[]) => void): void {
    this.onParticipantUpdate = callback;
  }

  setOnRemoteStream(callback: (userId: string, stream: MediaStream) => void): void {
    this.onRemoteStream = callback;
  }

  setOnConnectionStateChange(callback: (userId: string, state: string) => void): void {
    this.onConnectionStateChange = callback;
  }

  setOnVideoSaveProgress(callback: (progress: VideoSaveProgress) => void): void {
    this.onVideoSaveProgress = callback;
  }

  // Leave meeting
  leaveMeeting(): void {
    // Send leave message
    this.sendSignalingMessage({
      type: 'leave',
      data: {},
      from: this.userId,
      meetingId: this.meetingId
    });

    // Close all peer connections
    this.peerConnections.forEach(peerConnection => {
      peerConnection.close();
    });
    this.peerConnections.clear();

    // Stop local stream
    if (this.localStream) {
      this.localStream.getTracks().forEach(track => track.stop());
      this.localStream = null;
    }

    // Clear participants
    this.participants.clear();

    // Close signaling connection
    if (this.signalingSocket) {
      this.signalingSocket.close();
      this.signalingSocket = null;
    }
  }

  // Location tracking methods
  async getCurrentLocation(): Promise<{latitude: number, longitude: number, accuracy: number, address?: string}> {
    return new Promise((resolve, reject) => {
      if (!navigator.geolocation) {
        reject(new Error('Geolocation is not supported by this browser'));
        return;
      }

      // First try with high accuracy
      const highAccuracyOptions = {
        enableHighAccuracy: true,
        timeout: 15000,
        maximumAge: 0
      };

      navigator.geolocation.getCurrentPosition(
        async (position) => {
          const { latitude, longitude, accuracy } = position.coords;
          
          // Try to get address from coordinates (reverse geocoding)
          let address: string | undefined;
          try {
            address = await this.reverseGeocode(latitude, longitude);
          } catch (error) {
            console.warn('Could not get address from coordinates:', error);
          }

          resolve({
            latitude,
            longitude,
            accuracy,
            address
          });
        },
        async (error) => {
          console.error('High accuracy location failed:', error);
          
          // If high accuracy fails, try with lower accuracy as fallback
          if (error.code === error.POSITION_UNAVAILABLE) {
            console.log('Trying fallback location with lower accuracy...');
            
            const fallbackOptions = {
              enableHighAccuracy: false,
              timeout: 20000,
              maximumAge: 300000 // 5 minutes
            };

            navigator.geolocation.getCurrentPosition(
              async (position) => {
                const { latitude, longitude, accuracy } = position.coords;
                
                // Try to get address from coordinates (reverse geocoding)
                let address: string | undefined;
                try {
                  address = await this.reverseGeocode(latitude, longitude);
                } catch (error) {
                  console.warn('Could not get address from coordinates:', error);
                }

                resolve({
                  latitude,
                  longitude,
                  accuracy,
                  address
                });
              },
              (fallbackError) => {
                console.error('Fallback location also failed:', fallbackError);
                reject(fallbackError);
              },
              fallbackOptions
            );
          } else {
            reject(error);
          }
        },
        highAccuracyOptions
      );
    });
  }

  private async reverseGeocode(latitude: number, longitude: number): Promise<string> {
    try {
      // Using a free reverse geocoding service
      const response = await fetch(
        `https://api.bigdatacloud.net/data/reverse-geocode-client?latitude=${latitude}&longitude=${longitude}&localityLanguage=en`
      );
      
      if (!response.ok) {
        throw new Error('Reverse geocoding failed');
      }
      
      const data = await response.json();
      
      // Format address
      const parts = [];
      if (data.city) parts.push(data.city);
      if (data.principalSubdivision) parts.push(data.principalSubdivision);
      if (data.countryName) parts.push(data.countryName);
      
      return parts.join(', ');
    } catch (error) {
      console.warn('Reverse geocoding error:', error);
      return `${latitude.toFixed(4)}, ${longitude.toFixed(4)}`;
    }
  }

  async saveLocationToBackend(userRole: string, onPermissionNeeded?: () => void): Promise<void> {
    try {
      if (!this.claimId) {
        console.warn('No claimId available for location saving');
        return;
      }

      // Check if geolocation is supported
      if (!navigator.geolocation) {
        console.warn('Geolocation is not supported by this browser');
        return;
      }

      console.log('📍 Getting current location...');
      
      try {
        const location = await this.getCurrentLocation();
        console.log('📍 Location obtained:', location);

        const locationData = {
          claim_id: this.claimId,
          user_role: userRole,
          latitude: location.latitude,
          longitude: location.longitude,
          accuracy: location.accuracy,
          address: location.address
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
        
      } catch (locationError: any) {
        console.error('❌ Error getting location:', locationError);
        
        // Handle different types of location errors
        if (locationError.code === locationError.PERMISSION_DENIED && onPermissionNeeded) {
          console.log('📍 Location permission denied, showing permission popup');
          onPermissionNeeded();
        } else if (locationError.code === locationError.POSITION_UNAVAILABLE) {
          console.warn('📍 Location services unavailable (GPS disabled or poor signal)');
          // Don't show popup for POSITION_UNAVAILABLE as it's not a permission issue
        } else if (locationError.code === locationError.TIMEOUT) {
          console.warn('📍 Location request timed out');
          // Don't show popup for timeout as it might be temporary
        } else {
          console.warn('📍 Unknown location error:', locationError.message);
        }
        
        // Don't throw error to avoid breaking video functionality
      }
      
    } catch (error) {
      console.error('❌ Error saving location:', error);
      // Don't throw error to avoid breaking video functionality
    }
  }

  // Auto-save location when page loads (with permission handling)
  async autoSaveLocationOnPageLoad(userRole: string, onPermissionNeeded?: () => void): Promise<void> {
    try {
      if (!this.claimId) {
        console.warn('No claimId available for auto location saving');
        return;
      }

      console.log('🚀 Auto-saving location on page load...');
      
      // Check if geolocation is supported
      if (!navigator.geolocation) {
        console.warn('Geolocation is not supported by this browser');
        return;
      }

      // Try to get location with a shorter timeout for page load
      try {
        const location = await this.getCurrentLocation();
        console.log('📍 Auto-location obtained:', location);

        const locationData = {
          claim_id: this.claimId,
          user_role: userRole,
          latitude: location.latitude,
          longitude: location.longitude,
          accuracy: location.accuracy,
          address: location.address
        };

        console.log('📍 Auto-saving location to backend:', locationData);

        const response = await fetch('http://localhost:5000/api/webrtc/locations/save', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(locationData)
        });

        if (!response.ok) {
          const errorData = await response.json();
          throw new Error(`Failed to auto-save location: ${errorData.detail || 'Unknown error'}`);
        }

        const result = await response.json();
        console.log('✅ Auto-location saved successfully on page load:', result);
        
      } catch (locationError: any) {
        console.log('📍 Auto-location save failed:', locationError.message);
        
        // Handle different types of location errors
        if (locationError.code === locationError.PERMISSION_DENIED && onPermissionNeeded) {
          console.log('📍 Location permission denied on page load, showing permission popup');
          onPermissionNeeded();
        } else if (locationError.code === locationError.POSITION_UNAVAILABLE) {
          console.log('📍 Location services unavailable on page load (GPS disabled or poor signal)');
          // Don't show popup for POSITION_UNAVAILABLE as it's not a permission issue
        } else if (locationError.code === locationError.TIMEOUT) {
          console.log('📍 Location request timed out on page load - will retry later');
        } else {
          console.log('📍 Location unavailable on page load - will retry when video is turned on');
        }
        
        // Don't throw error to avoid breaking page load
      }
      
    } catch (error) {
      console.error('❌ Error in auto-save location on page load:', error);
      // Don't throw error to avoid breaking page load
    }
  }

  // Cleanup
  destroy(): void {
    this.leaveMeeting();
  }
}

// Utility functions for WebRTC
export const WebRTCUtils = {
  // Check if WebRTC is supported
  isSupported(): boolean {
    return !!(
      window.RTCPeerConnection &&
      window.RTCSessionDescription &&
      window.RTCIceCandidate &&
      navigator.mediaDevices &&
      navigator.mediaDevices.getUserMedia
    );
  },

  // Get available media devices
  async getMediaDevices(): Promise<MediaDeviceInfo[]> {
    try {
      const devices = await navigator.mediaDevices.enumerateDevices();
      return devices;
    } catch (error) {
      console.error('Error getting media devices:', error);
      return [];
    }
  },

  // Get camera devices
  async getCameraDevices(): Promise<MediaDeviceInfo[]> {
    const devices = await this.getMediaDevices();
    return devices.filter(device => device.kind === 'videoinput');
  },

  // Get microphone devices
  async getMicrophoneDevices(): Promise<MediaDeviceInfo[]> {
    const devices = await this.getMediaDevices();
    return devices.filter(device => device.kind === 'audioinput');
  },

  // Get speaker devices
  async getSpeakerDevices(): Promise<MediaDeviceInfo[]> {
    const devices = await this.getMediaDevices();
    return devices.filter(device => device.kind === 'audiooutput');
  },

  // Generate meeting link
  generateMeetingLink(meetingId: string, baseUrl?: string): string {
    const base = baseUrl || window.location.origin;
    return `${base}/video-call?meeting=${meetingId}`;
  },

  // Parse meeting ID from URL
  parseMeetingIdFromUrl(url?: string): string | null {
    const targetUrl = url || window.location.href;
    const urlParams = new URLSearchParams(new URL(targetUrl).search);
    return urlParams.get('meeting');
  },

  // Share meeting link
  async shareMeetingLink(meetingId: string, title?: string, text?: string): Promise<void> {
    const link = this.generateMeetingLink(meetingId);
    
    if (navigator.share) {
      try {
        await navigator.share({
          title: title || 'Join Video Call',
          text: text || 'Join my video call',
          url: link
        });
      } catch (error) {
        console.log('Share cancelled or failed:', error);
      }
    } else {
      // Fallback to clipboard
      try {
        await navigator.clipboard.writeText(link);
        alert('Meeting link copied to clipboard!');
      } catch (error) {
        console.error('Failed to copy to clipboard:', error);
        // Fallback to prompt
        prompt('Copy this meeting link:', link);
      }
    }
  },

  // Copy to clipboard
  async copyToClipboard(text: string): Promise<boolean> {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch (error) {
      console.error('Failed to copy to clipboard:', error);
      return false;
    }
  }
};

export default WebRTCService;
