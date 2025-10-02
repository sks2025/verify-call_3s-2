// Mock Signaling Server for WebRTC Testing
// This is a simple mock implementation for development and testing
// In production, you would use a real signaling server like Socket.IO, WebSocket, or Firebase

export interface SignalingMessage {
  type: 'offer' | 'answer' | 'ice-candidate' | 'join' | 'leave' | 'participant-update';
  data: any;
  from: string;
  to?: string;
  meetingId: string;
}

export interface SignalingServer {
  connect(): Promise<void>;
  disconnect(): void;
  send(message: SignalingMessage): void;
  onMessage(callback: (message: SignalingMessage) => void): void;
  onConnect(callback: () => void): void;
  onDisconnect(callback: () => void): void;
}

class MockSignalingServer implements SignalingServer {
  private messageCallback?: (message: SignalingMessage) => void;
  private connectCallback?: () => void;
  private disconnectCallback?: () => void;
  private isConnected = false;
  private meetingRooms: Map<string, Set<string>> = new Map();
  private participants: Map<string, any> = new Map();

  async connect(): Promise<void> {
    return new Promise((resolve) => {
      setTimeout(() => {
        this.isConnected = true;
        if (this.connectCallback) {
          this.connectCallback();
        }
        resolve();
      }, 1000);
    });
  }

  disconnect(): void {
    this.isConnected = false;
    if (this.disconnectCallback) {
      this.disconnectCallback();
    }
  }

  send(message: SignalingMessage): void {
    if (!this.isConnected) {
      console.warn('Signaling server not connected');
      return;
    }

    console.log('Sending message:', message);

    // Simulate message processing
    setTimeout(() => {
      this.handleMessage(message);
    }, 100);
  }

  private handleMessage(message: SignalingMessage): void {
    const { type, data, from, to, meetingId } = message;

    switch (type) {
      case 'join':
        this.handleJoin(from, data, meetingId);
        break;
      case 'leave':
        this.handleLeave(from, meetingId);
        break;
      case 'offer':
        this.handleOffer(from, to, data, meetingId);
        break;
      case 'answer':
        this.handleAnswer(from, to, data, meetingId);
        break;
      case 'ice-candidate':
        this.handleIceCandidate(from, to, data, meetingId);
        break;
      case 'participant-update':
        this.handleParticipantUpdate(from, data, meetingId);
        break;
    }
  }

  private handleJoin(userId: string, participantData: any, meetingId: string): void {
    // Add participant to meeting room
    if (!this.meetingRooms.has(meetingId)) {
      this.meetingRooms.set(meetingId, new Set());
    }
    
    this.meetingRooms.get(meetingId)!.add(userId);
    this.participants.set(userId, { ...participantData, meetingId });

    // Notify other participants in the room
    const roomParticipants = this.meetingRooms.get(meetingId)!;
    roomParticipants.forEach(participantId => {
      if (participantId !== userId) {
        this.sendToParticipant(participantId, {
          type: 'join',
          data: participantData,
          from: userId,
          meetingId
        });
      }
    });
  }

  private handleLeave(userId: string, meetingId: string): void {
    // Remove participant from meeting room
    const roomParticipants = this.meetingRooms.get(meetingId);
    if (roomParticipants) {
      roomParticipants.delete(userId);
    }
    
    this.participants.delete(userId);

    // Notify other participants
    if (roomParticipants) {
      roomParticipants.forEach(participantId => {
        this.sendToParticipant(participantId, {
          type: 'leave',
          data: {},
          from: userId,
          meetingId
        });
      });
    }
  }

  private handleOffer(from: string, to: string | undefined, offer: any, meetingId: string): void {
    if (to) {
      this.sendToParticipant(to, {
        type: 'offer',
        data: offer,
        from,
        to,
        meetingId
      });
    }
  }

  private handleAnswer(from: string, to: string | undefined, answer: any, meetingId: string): void {
    if (to) {
      this.sendToParticipant(to, {
        type: 'answer',
        data: answer,
        from,
        to,
        meetingId
      });
    }
  }

  private handleIceCandidate(from: string, to: string | undefined, candidate: any, meetingId: string): void {
    if (to) {
      this.sendToParticipant(to, {
        type: 'ice-candidate',
        data: candidate,
        from,
        to,
        meetingId
      });
    }
  }

  private handleParticipantUpdate(from: string, data: any, meetingId: string): void {
    // Update participant data
    const participant = this.participants.get(from);
    if (participant) {
      Object.assign(participant, data);
    }

    // Notify other participants in the room
    const roomParticipants = this.meetingRooms.get(meetingId);
    if (roomParticipants) {
      roomParticipants.forEach(participantId => {
        if (participantId !== from) {
          this.sendToParticipant(participantId, {
            type: 'participant-update',
            data,
            from,
            meetingId
          });
        }
      });
    }
  }

  private sendToParticipant(participantId: string, message: SignalingMessage): void {
    if (this.messageCallback) {
      // Simulate network delay
      setTimeout(() => {
        this.messageCallback!(message);
      }, Math.random() * 200 + 50);
    }
  }

  onMessage(callback: (message: SignalingMessage) => void): void {
    this.messageCallback = callback;
  }

  onConnect(callback: () => void): void {
    this.connectCallback = callback;
  }

  onDisconnect(callback: () => void): void {
    this.disconnectCallback = callback;
  }
}

// Factory function to create signaling server
export const createSignalingServer = (): SignalingServer => {
  return new MockSignalingServer();
};

// WebSocket-based signaling server (for real implementation)
export class WebSocketSignalingServer implements SignalingServer {
  private ws: WebSocket | null = null;
  private messageCallback?: (message: SignalingMessage) => void;
  private connectCallback?: () => void;
  private disconnectCallback?: () => void;
  private serverUrl: string;

  constructor(serverUrl: string) {
    this.serverUrl = serverUrl;
  }

  async connect(): Promise<void> {
    return new Promise((resolve, reject) => {
      try {
        this.ws = new WebSocket(this.serverUrl);
        
        this.ws.onopen = () => {
          if (this.connectCallback) {
            this.connectCallback();
          }
          resolve();
        };

        this.ws.onmessage = (event) => {
          try {
            const message = JSON.parse(event.data);
            if (this.messageCallback) {
              this.messageCallback(message);
            }
          } catch (error) {
            console.error('Error parsing signaling message:', error);
          }
        };

        this.ws.onclose = () => {
          if (this.disconnectCallback) {
            this.disconnectCallback();
          }
        };

        this.ws.onerror = (error) => {
          reject(error);
        };
      } catch (error) {
        reject(error);
      }
    });
  }

  disconnect(): void {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }

  send(message: SignalingMessage): void {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(message));
    } else {
      console.warn('WebSocket not connected');
    }
  }

  onMessage(callback: (message: SignalingMessage) => void): void {
    this.messageCallback = callback;
  }

  onConnect(callback: () => void): void {
    this.connectCallback = callback;
  }

  onDisconnect(callback: () => void): void {
    this.disconnectCallback = callback;
  }
}

export default MockSignalingServer;
