#!/usr/bin/env python3
"""
Mock WebRTC server for testing frontend functionality
"""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import uuid
import json
import asyncio
import logging
from datetime import datetime

app = FastAPI(title="Mock WebRTC Server")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock data storage
meetings = {}
participants = {}
active_connections = 0

# WebSocket connection management
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.meeting_connections: Dict[str, List[str]] = {}  # meeting_id -> [user_ids]

    async def connect(self, websocket: WebSocket, meeting_id: str, user_id: str):
        await websocket.accept()
        self.active_connections[user_id] = websocket
        
        if meeting_id not in self.meeting_connections:
            self.meeting_connections[meeting_id] = []
        self.meeting_connections[meeting_id].append(user_id)
        
        print(f"✅ User {user_id} connected to meeting {meeting_id}")
        return user_id

    def disconnect(self, user_id: str):
        if user_id in self.active_connections:
            del self.active_connections[user_id]
        
        # Remove from meeting connections
        for meeting_id, users in self.meeting_connections.items():
            if user_id in users:
                users.remove(user_id)
                if not users:  # If no users left, remove meeting
                    del self.meeting_connections[meeting_id]
                break
        
        print(f"❌ User {user_id} disconnected")

    async def send_personal_message(self, message: str, user_id: str):
        if user_id in self.active_connections:
            await self.active_connections[user_id].send_text(message)

    async def broadcast_to_meeting(self, message: str, meeting_id: str, exclude_user: str = None):
        if meeting_id in self.meeting_connections:
            for user_id in self.meeting_connections[meeting_id]:
                if user_id != exclude_user and user_id in self.active_connections:
                    try:
                        await self.active_connections[user_id].send_text(message)
                    except:
                        # Remove disconnected user
                        self.disconnect(user_id)

manager = ConnectionManager()

class MeetingCreate(BaseModel):
    meeting_name: Optional[str] = None
    user_name: str
    user_email: Optional[str] = None
    is_private: bool = False
    max_participants: int = 10

class MeetingResponse(BaseModel):
    id: int
    meeting_id: str
    meeting_name: Optional[str]
    created_by: str
    created_by_email: Optional[str]
    is_private: bool
    status: str
    started_at: datetime
    ended_at: Optional[datetime]
    max_participants: int
    duration_minutes: Optional[int]

@app.get("/api/webrtc/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "active_connections": active_connections,
        "active_meetings": len(meetings),
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/claims/{claim_id}")
async def get_claim(claim_id: str):
    """Mock claims endpoint for React app compatibility"""
    return {
        "id": int(claim_id) if claim_id.isdigit() else 123456,
        "patient_mobile": "+91-9876543210",
        "hospital_city": "Mumbai",
        "claim_number": claim_id,
        "status": "active",
        "created_at": datetime.now().isoformat()
    }

@app.get("/api/claims")
async def get_claims():
    """Mock claims list endpoint"""
    return {
        "claims": [
            {
                "id": 123456,
                "patient_mobile": "+91-9876543210",
                "hospital_city": "Mumbai",
                "claim_number": "123456",
                "status": "active"
            }
        ],
        "total": 1
    }

@app.get("/api/webrtc/stats")
async def get_stats():
    """Get server statistics"""
    return {
        "active_connections": active_connections,
        "active_meetings": len(meetings),
        "total_participants": sum(len(p) for p in participants.values()),
        "uptime": "mock_uptime"
    }

@app.post("/api/webrtc/meetings/create", response_model=MeetingResponse)
async def create_meeting(meeting_data: MeetingCreate):
    """Create a new meeting"""
    try:
        # Generate unique meeting ID
        meeting_id = str(uuid.uuid4())[:8]
        
        # Create meeting record
        meeting = {
            "id": len(meetings) + 1,
            "meeting_id": meeting_id,
            "meeting_name": meeting_data.meeting_name or f"Meeting {meeting_id}",
            "created_by": meeting_data.user_name,
            "created_by_email": meeting_data.user_email,
            "is_private": meeting_data.is_private,
            "max_participants": meeting_data.max_participants,
            "status": "active",
            "started_at": datetime.now(),
            "ended_at": None,
            "duration_minutes": None
        }
        
        meetings[meeting_id] = meeting
        participants[meeting_id] = []
        
        print(f"✅ Created meeting {meeting_id} by {meeting_data.user_name}")
        
        return MeetingResponse(**meeting)
        
    except Exception as e:
        print(f"❌ Error creating meeting: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/webrtc/meetings/{meeting_id}/info", response_model=MeetingResponse)
async def get_meeting_info(meeting_id: str):
    """Get meeting information"""
    if meeting_id not in meetings:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    return MeetingResponse(**meetings[meeting_id])

@app.get("/api/webrtc/meetings/{meeting_id}/participants")
async def get_meeting_participants(meeting_id: str):
    """Get meeting participants"""
    if meeting_id not in meetings:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    return participants.get(meeting_id, [])

@app.delete("/api/webrtc/meetings/{meeting_id}")
async def end_meeting(meeting_id: str, ended_by: str = "system"):
    """End a meeting"""
    if meeting_id not in meetings:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    meetings[meeting_id]["status"] = "ended"
    meetings[meeting_id]["ended_at"] = datetime.now()
    
    print(f"✅ Meeting {meeting_id} ended by {ended_by}")
    
    return {"message": f"Meeting {meeting_id} ended successfully"}

@app.get("/api/webrtc/meetings/{meeting_id}/chat")
async def get_chat_messages(meeting_id: str, limit: int = 50):
    """Get chat messages for a meeting"""
    if meeting_id not in meetings:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    # Return empty chat messages for now
    return []

@app.get("/api/webrtc/meetings/{meeting_id}/stats")
async def get_meeting_stats(meeting_id: str):
    """Get meeting statistics"""
    if meeting_id not in meetings:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    return {
        "meeting_id": meeting_id,
        "participant_count": len(participants.get(meeting_id, [])),
        "duration_minutes": 0,
        "status": meetings[meeting_id]["status"]
    }

@app.get("/api/webrtc/users/{user_email}/meetings")
async def get_user_meetings(user_email: str, limit: int = 10):
    """Get meetings for a user"""
    user_meetings = [
        meeting for meeting in meetings.values()
        if meeting.get("created_by_email") == user_email
    ]
    
    return user_meetings[:limit]

@app.websocket("/api/webrtc/ws/{meeting_id}/{user_id}")
async def websocket_endpoint(websocket: WebSocket, meeting_id: str, user_id: str):
    """WebSocket endpoint for WebRTC signaling"""
    global active_connections
    
    try:
        await manager.connect(websocket, meeting_id, user_id)
        active_connections += 1
        print(f"✅ WebSocket connection established: {meeting_id}/{user_id}")
        
        # Send welcome message
        await websocket.send_text(json.dumps({
            "type": "welcome",
            "message": f"Connected to meeting {meeting_id}",
            "user_id": user_id,
            "meeting_id": meeting_id
        }))
        
        # Notify other participants about new user
        await manager.broadcast_to_meeting(json.dumps({
            "type": "participant-joined",
            "user_id": user_id,
            "meeting_id": meeting_id,
            "timestamp": datetime.now().isoformat()
        }), meeting_id, exclude_user=user_id)
        
        # Keep connection alive and handle messages
        while True:
            try:
                data = await websocket.receive_text()
                message = json.loads(data)
                print(f"📨 Received message from {user_id}: {message}")
                
                # Handle different message types
                if message.get("type") == "join":
                    # Handle join message
                    await manager.broadcast_to_meeting(json.dumps({
                        "type": "participant-joined",
                        "user_id": user_id,
                        "data": message.get("data", {}),
                        "meeting_id": meeting_id,
                        "timestamp": datetime.now().isoformat()
                    }), meeting_id, exclude_user=user_id)
                    
                elif message.get("type") in ["offer", "answer", "ice-candidate"]:
                    # Forward WebRTC signaling messages to target user
                    target_user = message.get("to")
                    if target_user:
                        await manager.send_personal_message(json.dumps(message), target_user)
                    else:
                        # Broadcast to all other participants
                        await manager.broadcast_to_meeting(json.dumps(message), meeting_id, exclude_user=user_id)
                        
                elif message.get("type") == "participant-update":
                    # Broadcast participant updates
                    await manager.broadcast_to_meeting(json.dumps(message), meeting_id, exclude_user=user_id)
                    
                elif message.get("type") == "chat-message":
                    # Broadcast chat messages to all participants
                    await manager.broadcast_to_meeting(json.dumps(message), meeting_id)
                    
                else:
                    # Echo back unknown messages
                    await websocket.send_text(json.dumps({
                        "type": "echo",
                        "original": message,
                        "timestamp": datetime.now().isoformat()
                    }))
                
            except Exception as e:
                print(f"❌ Error processing message: {e}")
                break
                
    except WebSocketDisconnect:
        print(f"🔌 WebSocket disconnected: {meeting_id}/{user_id}")
    except Exception as e:
        print(f"❌ WebSocket error: {e}")
    finally:
        manager.disconnect(user_id)
        active_connections -= 1
        
        # Notify other participants about user leaving
        await manager.broadcast_to_meeting(json.dumps({
            "type": "participant-left",
            "user_id": user_id,
            "meeting_id": meeting_id,
            "timestamp": datetime.now().isoformat()
        }), meeting_id)
        
        print(f"🔌 WebSocket connection closed: {meeting_id}/{user_id}")

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Mock WebRTC Server...")
    print("📡 Server will be available at: http://localhost:5000")
    print("📚 API docs will be available at: http://localhost:5000/docs")
    uvicorn.run(app, host="0.0.0.0", port=5000)
