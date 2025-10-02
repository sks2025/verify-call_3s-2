from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException, Depends
from fastapi.responses import HTMLResponse
from typing import Dict, List, Optional, Any, Union
import json
import uuid
import asyncio
import logging
from datetime import datetime, timedelta
from pydantic import BaseModel
import redis
import os
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_session
from app.services.webrtc_service import WebRTCService
from app.services.video_upload_service import video_upload_service
from app.db.models import MeetingVideo, Images
from app.db import models
from app.db.schemas import (
    WebRTCMeetingCreate, 
    WebRTCMeetingResponse,
    WebRTCParticipantResponse,
    WebRTCChatMessageResponse,
    WebRTCJoinRequest,
    WebRTCStatsResponse,
    VideoRecordingCreate,
    VideoRecordingResponse,
    ImageCaptureCreate,
    ImageCaptureResponse,
    DualImageCaptureCreate,
    DualImageCaptureResponse,
    LocationCreate,
    LocationResponse
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/webrtc", tags=["WebRTC"])

# Redis connection for storing meeting data (optional)
try:
    redis_client = redis.Redis(
        host=os.getenv('REDIS_HOST', 'localhost'),
        port=int(os.getenv('REDIS_PORT', 6379)),
        db=0,
        decode_responses=True
    )
    # Test Redis connection
    redis_client.ping()
    logger.info("Redis connection established")
except Exception as e:
    logger.warning(f"Redis not available: {e}. Using in-memory storage only.")
    redis_client = None

# In-memory storage for active connections and meetings
class ConnectionManager:
    def __init__(self):
        # Active WebSocket connections: {user_id: websocket}
        self.active_connections: Dict[str, WebSocket] = {}
        # Meeting rooms: {meeting_id: {user_id: user_info}}
        self.meeting_rooms: Dict[str, Dict[str, Dict]] = {}
        # User to meeting mapping: {user_id: meeting_id}
        self.user_meetings: Dict[str, str] = {}

    async def connect(self, websocket: WebSocket, user_id: str, meeting_id: str, user_info: Dict):
        """Connect a user to a meeting room"""
        await websocket.accept()
        self.active_connections[user_id] = websocket
        
        # Add user to meeting room
        if meeting_id not in self.meeting_rooms:
            self.meeting_rooms[meeting_id] = {}
        
        self.meeting_rooms[meeting_id][user_id] = {
            **user_info,
            'connected_at': datetime.now().isoformat(),
            'is_connected': True
        }
        self.user_meetings[user_id] = meeting_id
        
        # Store meeting data in Redis
        await self.store_meeting_data(meeting_id)
        
        logger.info(f"User {user_id} connected to meeting {meeting_id}")
        
        # Notify other participants about new user
        await self.broadcast_to_meeting(meeting_id, {
            "type": "user_joined",
            "data": {
                "user_id": user_id,
                "user_info": user_info
            }
        }, exclude_user=user_id)

    async def disconnect(self, user_id: str):
        """Disconnect a user and clean up"""
        if user_id in self.active_connections:
            del self.active_connections[user_id]
        
        if user_id in self.user_meetings:
            meeting_id = self.user_meetings[user_id]
            
            # Remove user from meeting room
            if meeting_id in self.meeting_rooms and user_id in self.meeting_rooms[meeting_id]:
                del self.meeting_rooms[meeting_id][user_id]
                
                # If meeting is empty, clean it up
                if not self.meeting_rooms[meeting_id]:
                    del self.meeting_rooms[meeting_id]
                else:
                    # Notify remaining participants
                    await self.broadcast_to_meeting(meeting_id, {
                        "type": "user_left",
                        "data": {
                            "user_id": user_id
                        }
                    })
            
            del self.user_meetings[user_id]
            
            logger.info(f"User {user_id} disconnected from meeting {meeting_id}")

    async def send_personal_message(self, message: Dict, user_id: str):
        """Send a message to a specific user"""
        if user_id in self.active_connections:
            try:
                await self.active_connections[user_id].send_text(json.dumps(message))
            except Exception as e:
                logger.error(f"Error sending message to {user_id}: {e}")
                await self.disconnect(user_id)

    async def broadcast_to_meeting(self, meeting_id: str, message: Dict, exclude_user: Optional[str] = None):
        """Broadcast a message to all users in a meeting"""
        if meeting_id in self.meeting_rooms:
            for user_id in self.meeting_rooms[meeting_id]:
                if user_id != exclude_user:
                    await self.send_personal_message(message, user_id)

    async def store_meeting_data(self, meeting_id: str):
        """Store meeting data in Redis"""
        if meeting_id in self.meeting_rooms:
            meeting_data = {
                "meeting_id": meeting_id,
                "participants": self.meeting_rooms[meeting_id],
                "created_at": datetime.now().isoformat(),
                "last_activity": datetime.now().isoformat()
            }
            if redis_client:
                redis_client.setex(f"meeting:{meeting_id}", 3600, json.dumps(meeting_data))

    async def get_meeting_participants(self, meeting_id: str) -> List[Dict]:
        """Get list of participants in a meeting"""
        if meeting_id in self.meeting_rooms:
            return list(self.meeting_rooms[meeting_id].values())
        return []

    async def is_user_in_meeting(self, user_id: str, meeting_id: str) -> bool:
        """Check if user is in the specified meeting"""
        return (meeting_id in self.meeting_rooms and 
                user_id in self.meeting_rooms[meeting_id])

# Global connection manager
manager = ConnectionManager()

# Pydantic models
class JoinMeetingRequest(BaseModel):
    meeting_id: str
    user_name: str
    user_email: Optional[str] = None
    is_moderator: bool = False

class CreateMeetingRequest(BaseModel):
    meeting_name: Optional[str] = None
    user_name: str
    user_email: Optional[str] = None
    is_private: bool = False

class MeetingInfo(BaseModel):
    meeting_id: str
    meeting_name: Optional[str]
    participants: List[Dict]
    created_at: str
    is_active: bool

class SignalingMessage(BaseModel):
    type: str
    data: Any
    to: Optional[str] = None

# API Endpoints
@router.post("/meetings/create", response_model=WebRTCMeetingResponse)
async def create_meeting(request: WebRTCMeetingCreate, db: AsyncSession = Depends(get_session)):
    """Create a new meeting room"""
    try:
        webrtc_service = WebRTCService(db)
        meeting = await webrtc_service.create_meeting(request)
        
        logger.info(f"Created meeting {meeting.meeting_id} by {request.user_name}")
        
        return meeting
        
    except Exception as e:
        logger.error(f"Error creating meeting: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/meetings/{meeting_id}/info", response_model=WebRTCMeetingResponse)
async def get_meeting_info(meeting_id: str, db: AsyncSession = Depends(get_session)):
    """Get meeting information"""
    try:
        webrtc_service = WebRTCService(db)
        meeting = await webrtc_service.get_meeting(meeting_id)
        
        if not meeting:
            raise HTTPException(status_code=404, detail="Meeting not found")
        
        return meeting
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting meeting info: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/meetings/{meeting_id}/participants", response_model=List[WebRTCParticipantResponse])
async def get_meeting_participants(meeting_id: str, db: AsyncSession = Depends(get_session)):
    """Get list of participants in a meeting"""
    try:
        webrtc_service = WebRTCService(db)
        participants = await webrtc_service.get_meeting_participants(meeting_id)
        return participants
        
    except Exception as e:
        logger.error(f"Error getting participants: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/meetings/{meeting_id}")
async def end_meeting(meeting_id: str, ended_by: str = "system", db: AsyncSession = Depends(get_session)):
    """End a meeting and disconnect all participants"""
    try:
        webrtc_service = WebRTCService(db)
        
        # End meeting in database
        success = await webrtc_service.end_meeting(meeting_id, ended_by)
        
        if not success:
            raise HTTPException(status_code=404, detail="Meeting not found")
        
        # Notify all participants via WebSocket
        if meeting_id in manager.meeting_rooms:
            await manager.broadcast_to_meeting(meeting_id, {
                "type": "meeting_ended",
                "data": {
                    "meeting_id": meeting_id,
                    "message": "Meeting has been ended by the host"
                }
            })
            
            # Disconnect all participants
            participants = list(manager.meeting_rooms[meeting_id].keys())
            for user_id in participants:
                await manager.disconnect(user_id)
        
        # Clean up Redis
        if redis_client:
            redis_client.delete(f"meeting:{meeting_id}")
            redis_client.delete(f"meeting_info:{meeting_id}")
        
        logger.info(f"Meeting {meeting_id} ended by {ended_by}")
        
        return {"success": True, "message": "Meeting ended successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error ending meeting: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# WebSocket endpoint for WebRTC signaling
@router.websocket("/ws/{meeting_id}/{user_id}")
async def websocket_endpoint(websocket: WebSocket, meeting_id: str, user_id: str):
    """WebSocket endpoint for WebRTC signaling"""
    # Get database session
    async for db in get_session():
        webrtc_service = WebRTCService(db)
        
        try:
            # Get user info from database or create default
            user_info = {
                "user_id": user_id,
                "user_name": f"User {user_id}",
                "joined_at": datetime.now().isoformat()
            }
            
            # Connect to WebSocket manager
            await manager.connect(websocket, user_id, meeting_id, user_info)
            
            # Join meeting in database
            join_request = WebRTCJoinRequest(
                meeting_id=meeting_id,
                user_name=user_info["user_name"],
                user_email=None,
                is_moderator=False
            )
            
            # Get client IP
            client_ip = websocket.client.host if websocket.client else None
            
            await webrtc_service.join_meeting(join_request, user_id, client_ip)
            
            # Send current participants to the new user
            participants = await manager.get_meeting_participants(meeting_id)
            await manager.send_personal_message({
                "type": "meeting_info",
                "data": {
                    "meeting_id": meeting_id,
                    "participants": participants
                }
            }, user_id)
        
            while True:
                # Receive message from client
                data = await websocket.receive_text()
                message = json.loads(data)
                
                logger.info(f"Received message from {user_id}: {message['type']}")
                
                # Handle different message types
                if message["type"] == "offer":
                    # Forward offer to target user
                    target_user = message.get("to")
                    if target_user:
                        await manager.send_personal_message({
                            "type": "offer",
                            "data": message["data"],
                            "from": user_id
                        }, target_user)
                
                elif message["type"] == "answer":
                    # Forward answer to target user
                    target_user = message.get("to")
                    if target_user:
                        await manager.send_personal_message({
                            "type": "answer",
                            "data": message["data"],
                            "from": user_id
                        }, target_user)
                
                elif message["type"] == "ice-candidate":
                    # Forward ICE candidate to target user
                    target_user = message.get("to")
                    if target_user:
                        await manager.send_personal_message({
                            "type": "ice-candidate",
                            "data": message["data"],
                            "from": user_id
                        }, target_user)
                
                elif message["type"] == "chat":
                    # Save chat message to database
                    chat_message = await webrtc_service.save_chat_message(
                        meeting_id=meeting_id,
                        user_id=user_id,
                        user_name=user_info["user_name"],
                        message=message["data"]["message"],
                        message_type=message["data"].get("message_type", "text")
                    )
                    
                    # Broadcast chat message to all participants
                    await manager.broadcast_to_meeting(meeting_id, {
                        "type": "chat",
                        "data": {
                            "id": chat_message.id,
                            "from": user_id,
                            "from_name": user_info["user_name"],
                            "message": message["data"]["message"],
                            "message_type": message["data"].get("message_type", "text"),
                            "timestamp": chat_message.created_at.isoformat()
                        }
                    })
                
                elif message["type"] == "user_update":
                    # Update user info and broadcast
                    if meeting_id in manager.meeting_rooms and user_id in manager.meeting_rooms[meeting_id]:
                        manager.meeting_rooms[meeting_id][user_id].update(message["data"])
                        await manager.broadcast_to_meeting(meeting_id, {
                            "type": "user_update",
                            "data": {
                                "user_id": user_id,
                                "updates": message["data"]
                            }
                        }, exclude_user=user_id)
                
                elif message["type"] == "ping":
                    # Respond to ping with pong
                    await manager.send_personal_message({
                        "type": "pong",
                        "data": {"timestamp": datetime.now().isoformat()}
                    }, user_id)
                
                # Store meeting activity
                await manager.store_meeting_data(meeting_id)
                
        except WebSocketDisconnect:
            logger.info(f"WebSocket disconnected for user {user_id}")
            # Leave meeting in database
            await webrtc_service.leave_meeting(meeting_id, user_id)
            await manager.disconnect(user_id)
        except Exception as e:
            logger.error(f"Error in WebSocket connection for {user_id}: {e}")
            # Leave meeting in database
            await webrtc_service.leave_meeting(meeting_id, user_id)
            await manager.disconnect(user_id)
        finally:
            # Close database session
            await db.close()

# Health check endpoint
@router.get("/health")
async def health_check():
    """Health check for WebRTC service"""
    return {
        "status": "healthy",
        "active_connections": len(manager.active_connections),
        "active_meetings": len(manager.meeting_rooms),
        "timestamp": datetime.now().isoformat()
    }

# Statistics endpoint
@router.get("/stats")
async def get_stats():
    """Get WebRTC service statistics"""
    total_participants = sum(len(participants) for participants in manager.meeting_rooms.values())
    
    return {
        "active_connections": len(manager.active_connections),
        "active_meetings": len(manager.meeting_rooms),
        "total_participants": total_participants,
        "meeting_rooms": {
            meeting_id: {
                "participants": len(participants),
                "participant_list": list(participants.keys())
            }
            for meeting_id, participants in manager.meeting_rooms.items()
        },
        "timestamp": datetime.now().isoformat()
    }

# Chat messages endpoint
@router.get("/meetings/{meeting_id}/chat", response_model=List[WebRTCChatMessageResponse])
async def get_chat_messages(meeting_id: str, limit: int = 50, db: AsyncSession = Depends(get_session)):
    """Get chat messages for a meeting"""
    try:
        webrtc_service = WebRTCService(db)
        messages = await webrtc_service.get_chat_messages(meeting_id, limit)
        return messages
        
    except Exception as e:
        logger.error(f"Error getting chat messages: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Meeting stats endpoint
@router.get("/meetings/{meeting_id}/stats")
async def get_meeting_stats(meeting_id: str, db: AsyncSession = Depends(get_session)):
    """Get meeting statistics"""
    try:
        webrtc_service = WebRTCService(db)
        stats = await webrtc_service.get_meeting_stats(meeting_id)
        return stats
        
    except Exception as e:
        logger.error(f"Error getting meeting stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# User meetings endpoint
@router.get("/users/{user_email}/meetings", response_model=List[WebRTCMeetingResponse])
async def get_user_meetings(user_email: str, limit: int = 10, db: AsyncSession = Depends(get_session)):
    """Get meetings created by a user"""
    try:
        webrtc_service = WebRTCService(db)
        meetings = await webrtc_service.get_user_meetings(user_email, limit)
        return meetings
        
    except Exception as e:
        logger.error(f"Error getting user meetings: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Meeting history endpoint
@router.get("/meetings/history")
async def get_meeting_history(limit: int = 10, db: AsyncSession = Depends(get_session)):
    """Get recent meeting history"""
    try:
        webrtc_service = WebRTCService(db)
        # This would need to be implemented in the service
        return {
            "meetings": [],
            "message": "Meeting history endpoint ready for implementation"
        }
        
    except Exception as e:
        logger.error(f"Error getting meeting history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Video Recording API
@router.post("/recordings/save", response_model=VideoRecordingResponse)
async def save_video_recording(
    recording_data: VideoRecordingCreate, 
    db: AsyncSession = Depends(get_session)
):
    """Save a video recording from the frontend"""
    try:
        # Save base64 video data to file
        file_result = video_upload_service.save_base64_video_to_file(
            base64_data=recording_data.video_data,
            video_format=recording_data.video_format,
            claim_id=recording_data.claim_id,
            user_id=recording_data.user_id,
            meeting_id=recording_data.meeting_id
        )
        
        if not file_result["success"]:
            logger.error(f"Failed to save video file: {file_result.get('error')}")
            raise HTTPException(status_code=500, detail=f"Failed to save video file: {file_result.get('error')}")
        
        # Use actual file size from saved file
        file_size_bytes = file_result["file_size"]
        
        # Create video recording record with full URLs
        video_recording = MeetingVideo(
            meeting_id=recording_data.meeting_id,
            claim_id=recording_data.claim_id,
            user_id=recording_data.user_id,
            user_name=recording_data.user_name,
            video_data=recording_data.video_data,  # Keep base64 for backward compatibility
            video_format=recording_data.video_format,
            duration_seconds=recording_data.duration_seconds,
            file_size_bytes=file_size_bytes,
            recording_type=recording_data.recording_type,
            view_url=file_result["full_view_url"],  # Save full URL in view_url
            file_path=file_result["relative_path"],  # Save relative path
            filename=file_result["filename"]  # Save filename
        )
        
        db.add(video_recording)
        await db.commit()
        await db.refresh(video_recording)
        
        logger.info(f"Video recording saved: ID {video_recording.id}, Meeting {recording_data.meeting_id}, Claim {recording_data.claim_id}, User {recording_data.user_id}")
        logger.info(f"Video file saved: {file_result['filename']} ({file_size_bytes} bytes)")
        
        # Create response with view URL and file info
        response = VideoRecordingResponse.from_orm(video_recording)
        # Use database-stored view_url (full URL) as primary view_url
        response.view_url = video_recording.view_url  # This is now the full URL
        response.download_url = f"/api/webrtc/recordings/{video_recording.id}/download"
        
        # Add file information to response
        response.file_path = video_recording.file_path
        response.filename = video_recording.filename
        
        return response
        
    except Exception as e:
        logger.error(f"Error saving video recording: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/recordings/{meeting_id}", response_model=List[VideoRecordingResponse])
async def get_meeting_recordings(
    meeting_id: str,
    db: AsyncSession = Depends(get_session)
):
    """Get all video recordings for a meeting"""
    try:
        from sqlalchemy import select
        
        result = await db.execute(
            select(MeetingVideo).filter(MeetingVideo.meeting_id == meeting_id)
        )
        recordings = result.scalars().all()
        
        return [VideoRecordingResponse.from_orm(recording) for recording in recordings]
        
    except Exception as e:
        logger.error(f"Error getting meeting recordings: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/recordings/{meeting_id}/{recording_id}/download")
async def download_video_recording(
    meeting_id: str,
    recording_id: int,
    db: AsyncSession = Depends(get_session)
):
    """Download a specific video recording"""
    try:
        from sqlalchemy import select
        
        result = await db.execute(
            select(MeetingVideo).filter(
                MeetingVideo.id == recording_id,
                MeetingVideo.meeting_id == meeting_id
            )
        )
        recording = result.scalar_one_or_none()
        
        if not recording:
            raise HTTPException(status_code=404, detail="Recording not found")
        
        # Return the base64 video data
        return {
            "id": recording.id,
            "meeting_id": recording.meeting_id,
            "user_id": recording.user_id,
            "user_name": recording.user_name,
            "video_data": recording.video_data,
            "video_format": recording.video_format,
            "duration_seconds": recording.duration_seconds,
            "file_size_bytes": recording.file_size_bytes,
            "recording_type": recording.recording_type,
            "created_at": recording.created_at
        }
        
    except Exception as e:
        logger.error(f"Error downloading video recording: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Image Capture API
@router.post("/images/capture", response_model=ImageCaptureResponse)
async def capture_image(
    image_data: ImageCaptureCreate, 
    db: AsyncSession = Depends(get_session)
):
    """Capture and save an image from the frontend"""
    try:
        # Calculate file size from base64 data
        file_size_bytes = len(image_data.image_data.encode('utf-8'))
        
        # Create image record
        image = Images(
            meeting_id=image_data.meeting_id,
            user_id=image_data.user_id,
            user_name=image_data.user_name,
            image_data=image_data.image_data,
            image_format=image_data.image_format,
            image_type=image_data.image_type,
            file_size_bytes=file_size_bytes
        )
        
        db.add(image)
        await db.commit()
        await db.refresh(image)
        
        logger.info(f"Image captured: ID {image.id}, Meeting {image_data.meeting_id}, User {image_data.user_id}, Type {image_data.image_type}")
        
        return ImageCaptureResponse.from_orm(image)
        
    except Exception as e:
        logger.error(f"Error capturing image: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/images/capture-dual", response_model=DualImageCaptureResponse)
async def capture_dual_images(
    dual_image_data: DualImageCaptureCreate, 
    db: AsyncSession = Depends(get_session)
):
    """Capture and save both doctor and patient images in one request"""
    try:
        # Save doctor image to file
        doctor_file_result = video_upload_service.save_base64_image_to_file(
            base64_data=dual_image_data.doctor_image_data,
            image_format=dual_image_data.image_format,
            claim_id=dual_image_data.claim_id,
            user_id='doctor_001',
            image_type='doctor_selfie'
        )
        
        # Save patient image to file
        patient_file_result = video_upload_service.save_base64_image_to_file(
            base64_data=dual_image_data.patient_image_data,
            image_format=dual_image_data.image_format,
            claim_id=dual_image_data.claim_id,
            user_id='patient_001',
            image_type='patient_image'
        )
        
        # Use actual file sizes from saved files
        doctor_file_size = doctor_file_result["file_size"] if doctor_file_result["success"] else len(dual_image_data.doctor_image_data.encode('utf-8'))
        patient_file_size = patient_file_result["file_size"] if patient_file_result["success"] else len(dual_image_data.patient_image_data.encode('utf-8'))
        
        # Create doctor image record
        doctor_image = Images(
            meeting_id=dual_image_data.meeting_id,
            claim_id=dual_image_data.claim_id,
            user_id='doctor_001',
            user_name='Dr. Smith',
            image_data=dual_image_data.doctor_image_data,
            image_format=dual_image_data.image_format,
            image_type='doctor_selfie',
            file_size_bytes=doctor_file_size,
            view_url=doctor_file_result["full_view_url"] if doctor_file_result["success"] else None,  # Save full URL in view_url
            file_path=doctor_file_result["relative_path"] if doctor_file_result["success"] else None,  # Save relative path
            filename=doctor_file_result["filename"] if doctor_file_result["success"] else None  # Save filename
        )
        
        # Create patient image record
        patient_image = Images(
            meeting_id=dual_image_data.meeting_id,
            claim_id=dual_image_data.claim_id,
            user_id='patient_001',
            user_name='Patient',
            image_data=dual_image_data.patient_image_data,
            image_format=dual_image_data.image_format,
            image_type='patient_image',
            file_size_bytes=patient_file_size,
            view_url=patient_file_result["full_view_url"] if patient_file_result["success"] else None,  # Save full URL in view_url
            file_path=patient_file_result["relative_path"] if patient_file_result["success"] else None,  # Save relative path
            filename=patient_file_result["filename"] if patient_file_result["success"] else None  # Save filename
        )
        
        # Save both images
        db.add(doctor_image)
        db.add(patient_image)
        await db.commit()
        await db.refresh(doctor_image)
        await db.refresh(patient_image)
        
        logger.info(f"Dual images captured: Doctor ID {doctor_image.id}, Patient ID {patient_image.id}, Meeting {dual_image_data.meeting_id}, Claim {dual_image_data.claim_id}")
        
        # Create response with view URLs
        doctor_response = ImageCaptureResponse.from_orm(doctor_image)
        # Use database-stored view_url (full URL) as primary view_url
        doctor_response.view_url = doctor_image.view_url  # This is now the full URL
        doctor_response.download_url = f"/api/webrtc/images/{doctor_image.id}/download"
        
        patient_response = ImageCaptureResponse.from_orm(patient_image)
        # Use database-stored view_url (full URL) as primary view_url
        patient_response.view_url = patient_image.view_url  # This is now the full URL
        patient_response.download_url = f"/api/webrtc/images/{patient_image.id}/download"
        
        return DualImageCaptureResponse(
            doctor_image=doctor_response,
            patient_image=patient_response
        )
        
    except Exception as e:
        logger.error(f"Error capturing dual images: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/images/{meeting_id}", response_model=List[ImageCaptureResponse])
async def get_meeting_images(
    meeting_id: str,
    db: AsyncSession = Depends(get_session)
):
    """Get all images for a meeting"""
    try:
        from sqlalchemy import select
        
        result = await db.execute(
            select(Images).filter(Images.meeting_id == meeting_id)
        )
        images = result.scalars().all()
        
        return [ImageCaptureResponse.from_orm(image) for image in images]
        
    except Exception as e:
        logger.error(f"Error getting meeting images: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/images/{meeting_id}/{image_id}/download")
async def download_image(
    meeting_id: str,
    image_id: int,
    db: AsyncSession = Depends(get_session)
):
    """Download a specific image"""
    try:
        from sqlalchemy import select
        
        result = await db.execute(
            select(Images).filter(
                Images.id == image_id,
                Images.meeting_id == meeting_id
            )
        )
        image = result.scalar_one_or_none()
        
        if not image:
            raise HTTPException(status_code=404, detail="Image not found")
        
        # Return the base64 image data
        return {
            "id": image.id,
            "meeting_id": image.meeting_id,
            "user_id": image.user_id,
            "user_name": image.user_name,
            "image_data": image.image_data,
            "image_format": image.image_format,
            "image_type": image.image_type,
            "file_size_bytes": image.file_size_bytes,
            "captured_at": image.captured_at
        }
        
    except Exception as e:
        logger.error(f"Error downloading image: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Cleanup old meetings (background task)
async def cleanup_old_meetings():
    """Clean up old inactive meetings"""
    while True:
        try:
            # Get all meeting keys from Redis (if available)
            if redis_client:
                meeting_keys = redis_client.keys("meeting:*")
                current_time = datetime.now()
                
                for key in meeting_keys:
                    meeting_data = redis_client.get(key)
                    if meeting_data:
                        meeting = json.loads(meeting_data)
                        last_activity = datetime.fromisoformat(meeting.get("last_activity", current_time.isoformat()))
                        
                        # If meeting has been inactive for more than 1 hour, clean it up
                        if current_time - last_activity > timedelta(hours=1):
                            meeting_id = meeting["meeting_id"]
                            redis_client.delete(key)
                            redis_client.delete(f"meeting_info:{meeting_id}")
                            logger.info(f"Cleaned up old meeting: {meeting_id}")
            
            # Wait 30 minutes before next cleanup
            await asyncio.sleep(1800)
            
        except Exception as e:
            logger.error(f"Error in cleanup task: {e}")
            await asyncio.sleep(300)  # Wait 5 minutes on error

# Video viewing endpoint
@router.get("/recordings/{recording_id}/view")
async def view_video_recording(
    recording_id: int,
    db: AsyncSession = Depends(get_session)
):
    """View a video recording by ID - returns the video data as a response"""
    try:
        result = await db.execute(select(MeetingVideo).where(MeetingVideo.id == recording_id))
        recording = result.scalar_one_or_none()
        
        if not recording:
            raise HTTPException(status_code=404, detail="Video recording not found")
        
        # Return video as base64 data URL
        from fastapi.responses import Response
        import base64
        
        # Decode base64 data
        video_data = base64.b64decode(recording.video_data)
        
        # Return as video response
        return Response(
            content=video_data,
            media_type=f"video/{recording.video_format}",
            headers={"Content-Disposition": f"inline; filename=recording_{recording_id}.{recording.video_format}"}
        )
        
    except Exception as e:
        logger.error(f"Error viewing video recording {recording_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Video recording download endpoint
@router.get("/recordings/{recording_id}/download")
async def download_video_recording(
    recording_id: int,
    db: AsyncSession = Depends(get_session)
):
    """Download video recording file"""
    try:
        result = await db.execute(select(MeetingVideo).where(MeetingVideo.id == recording_id))
        recording = result.scalar_one_or_none()
        
        if not recording:
            raise HTTPException(status_code=404, detail="Video recording not found")
        
        # Return video data with download headers
        from fastapi.responses import Response
        import base64
        
        # Decode base64 video data
        video_data = base64.b64decode(recording.video_data)
        
        return Response(
            content=video_data,
            media_type=f"video/{recording.video_format}",
            headers={
                "Content-Disposition": f"attachment; filename=recording_{recording_id}_{recording.user_name}.{recording.video_format}",
                "Cache-Control": "public, max-age=3600"
            }
        )
        
    except Exception as e:
        logger.error(f"Error downloading video recording {recording_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Image viewing endpoint
@router.get("/images/{image_id}/view")
async def view_image(
    image_id: int,
    db: AsyncSession = Depends(get_session)
):
    """View an image by ID - returns the image data as a response"""
    try:
        result = await db.execute(select(Images).where(Images.id == image_id))
        image = result.scalar_one_or_none()
        
        if not image:
            raise HTTPException(status_code=404, detail="Image not found")
        
        # Return image as base64 data URL
        from fastapi.responses import Response
        import base64
        
        # Decode base64 data
        image_data = base64.b64decode(image.image_data)
        
        # Return as image response
        return Response(
            content=image_data,
            media_type=f"image/{image.image_format}",
            headers={"Content-Disposition": f"inline; filename=image_{image_id}.{image.image_format}"}
        )
        
    except Exception as e:
        logger.error(f"Error viewing image {image_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Image download endpoint
@router.get("/images/{image_id}/download")
async def download_image(
    image_id: int,
    db: AsyncSession = Depends(get_session)
):
    """Download image file"""
    try:
        result = await db.execute(select(Images).where(Images.id == image_id))
        image = result.scalar_one_or_none()
        
        if not image:
            raise HTTPException(status_code=404, detail="Image not found")
        
        # Return image data with download headers
        from fastapi.responses import Response
        import base64
        
        # Decode base64 image data
        image_data = base64.b64decode(image.image_data)
        
        return Response(
            content=image_data,
            media_type=f"image/{image.image_format}",
            headers={
                "Content-Disposition": f"attachment; filename=image_{image_id}_{image.user_name}.{image.image_format}",
                "Cache-Control": "public, max-age=3600"
            }
        )
        
    except Exception as e:
        logger.error(f"Error downloading image {image_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Get images by claim ID or claim number
@router.get("/claims/{claim_id_or_number}/images", response_model=List[ImageCaptureResponse])
async def get_claim_images(
    claim_id_or_number: Union[int, str],
    db: AsyncSession = Depends(get_session)
):
    """Get all images for a specific claim (supports both ID and claim number)"""
    try:
        # First, resolve the claim to get its numeric ID
        from app.db.models import Claim
        
        # Check if it's a numeric ID or alphanumeric claim number
        if isinstance(claim_id_or_number, int) or (isinstance(claim_id_or_number, str) and claim_id_or_number.isdigit() and len(claim_id_or_number) <= 5):
            # It's a numeric ID
            claim_id = int(claim_id_or_number)
            claim_result = await db.execute(select(Claim).where(Claim.id == claim_id))
        else:
            # It's an alphanumeric claim number
            claim_result = await db.execute(select(Claim).where(Claim.claim_number == claim_id_or_number))
        
        claim = claim_result.scalar_one_or_none()
        if not claim:
            raise HTTPException(status_code=404, detail=f"Claim not found: {claim_id_or_number}")
        
        claim_id = claim.id
        
        result = await db.execute(select(Images).where(Images.claim_id == claim_id))
        images = result.scalars().all()
        
        # Create response with view and download URLs
        response_images = []
        for image in images:
            img_response = ImageCaptureResponse.from_orm(image)
            # Use database-stored view_url (folder path) if available, otherwise use API endpoint
            img_response.view_url = image.view_url if image.view_url else f"/api/webrtc/images/{image.id}/view"
            # Add download URL to the response
            img_response.download_url = f"/api/webrtc/images/{image.id}/download"
            response_images.append(img_response)
        
        return response_images
        
    except Exception as e:
        logger.error(f"Error getting images for claim {claim_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Get recordings by claim ID or claim number
@router.get("/claims/{claim_id_or_number}/recordings")
async def get_claim_recordings(
    claim_id_or_number: Union[int, str],
    db: AsyncSession = Depends(get_session)
):
    """Get all recordings for a specific claim (supports both ID and claim number)"""
    try:
        # First, resolve the claim to get its numeric ID
        from app.db.models import Claim
        
        # Check if it's a numeric ID or alphanumeric claim number
        if isinstance(claim_id_or_number, int) or (isinstance(claim_id_or_number, str) and claim_id_or_number.isdigit() and len(claim_id_or_number) <= 5):
            # It's a numeric ID
            claim_id = int(claim_id_or_number)
            claim_result = await db.execute(select(Claim).where(Claim.id == claim_id))
        else:
            # It's an alphanumeric claim number
            claim_result = await db.execute(select(Claim).where(Claim.claim_number == claim_id_or_number))
        
        claim = claim_result.scalar_one_or_none()
        if not claim:
            raise HTTPException(status_code=404, detail=f"Claim not found: {claim_id_or_number}")
        
        claim_id = claim.id
        
        # Get S3 recordings
        result = await db.execute(select(models.Recording).where(models.Recording.claim_id == claim_id))
        s3_recordings = result.scalars().all()
        
        # Get video recordings
        video_result = await db.execute(select(MeetingVideo).where(MeetingVideo.claim_id == claim_id))
        video_recordings = video_result.scalars().all()
        
        # Format S3 recordings
        formatted_s3_recordings = [
            {
                "id": rec.id,
                "type": "s3_recording",
                "s3_key": rec.s3_key,
                "s3_url": rec.s3_url,
                "duration_sec": rec.duration_sec,
                "created_at": rec.created_at,
                "mime_type": rec.mime_type,
                "view_url": rec.s3_url  # S3 URL can be used directly to view
            }
            for rec in s3_recordings
        ]
        
        # Format video recordings
        formatted_video_recordings = [
            {
                "id": rec.id,
                "type": "video_recording",
                "meeting_id": rec.meeting_id,
                "user_id": rec.user_id,
                "user_name": rec.user_name,
                "video_format": rec.video_format,
                "duration_seconds": rec.duration_seconds,
                "file_size_bytes": rec.file_size_bytes,
                "recording_type": rec.recording_type,
                "created_at": rec.created_at,
                "view_url": f"/api/webrtc/recordings/{rec.id}/view",
                "download_url": f"/api/webrtc/recordings/{rec.id}/download"
            }
            for rec in video_recordings
        ]
        
        # Combine all recordings
        all_recordings = formatted_s3_recordings + formatted_video_recordings
        
        return {
            "claim_id": claim_id,
            "recordings": all_recordings,
            "s3_recordings": formatted_s3_recordings,
            "video_recordings": formatted_video_recordings,
            "total_recordings": len(all_recordings)
        }
        
    except Exception as e:
        logger.error(f"Error getting recordings for claim {claim_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Get all media (images + recordings) by claim ID or claim number
@router.get("/claims/{claim_id_or_number}/media")
async def get_claim_media(
    claim_id_or_number: Union[int, str],
    db: AsyncSession = Depends(get_session)
):
    """Get all media (images and recordings) for a specific claim (supports both ID and claim number)"""
    try:
        # First, resolve the claim to get its numeric ID
        from app.db.models import Claim
        
        # Check if it's a numeric ID or alphanumeric claim number
        if isinstance(claim_id_or_number, int) or (isinstance(claim_id_or_number, str) and claim_id_or_number.isdigit() and len(claim_id_or_number) <= 5):
            # It's a numeric ID
            claim_id = int(claim_id_or_number)
            claim_result = await db.execute(select(Claim).where(Claim.id == claim_id))
        else:
            # It's an alphanumeric claim number
            claim_result = await db.execute(select(Claim).where(Claim.claim_number == claim_id_or_number))
        
        claim = claim_result.scalar_one_or_none()
        if not claim:
            raise HTTPException(status_code=404, detail=f"Claim not found: {claim_id_or_number}")
        
        claim_id = claim.id
        
        # Get images
        images_result = await db.execute(select(Images).where(Images.claim_id == claim_id))
        images = images_result.scalars().all()
        
        # Get recordings from both Recording and MeetingVideo tables
        recordings_result = await db.execute(select(models.Recording).where(models.Recording.claim_id == claim_id))
        recordings = recordings_result.scalars().all()
        
        # Get meeting videos (local file recordings)
        meeting_videos_result = await db.execute(select(models.MeetingVideo).where(models.MeetingVideo.claim_id == claim_id))
        meeting_videos = meeting_videos_result.scalars().all()
        
        # Get location data for this claim (get the first one if multiple exist)
        location_result = await db.execute(select(models.Location).where(models.Location.claim_id == claim_id).order_by(models.Location.created_at.desc()).limit(1))
        location = location_result.scalar_one_or_none()
        
        # Format images with view and download URLs (use database URLs if available)
        formatted_images = []
        for image in images:
            img_response = ImageCaptureResponse.from_orm(image)
            # Use database-stored view_url if available, otherwise use API endpoint
            img_response.view_url = image.view_url if image.view_url else f"/api/webrtc/images/{image.id}/view"
            img_response.download_url = f"/api/webrtc/images/{image.id}/download"
            # Convert to dictionary for PDF generation
            img_dict = {
                "id": img_response.id,
                "meeting_id": img_response.meeting_id,
                "claim_id": img_response.claim_id,
                "user_id": img_response.user_id,
                "user_name": img_response.user_name,
                "image_format": img_response.image_format,
                "image_type": img_response.image_type,
                "file_size_bytes": img_response.file_size_bytes,
                "captured_at": img_response.captured_at,
                "view_url": img_response.view_url,
                "download_url": img_response.download_url
            }
            formatted_images.append(img_dict)
        
        # Format recordings with both S3 and local file URLs
        formatted_recordings = []
        
        # Add S3 recordings (from Recording table)
        for rec in recordings:
            recording_data = {
                "id": rec.id,
                "claim_id": rec.claim_id,
                "s3_key": rec.s3_key,
                "s3_url": rec.s3_url,
                "duration_sec": rec.duration_sec,
                "created_at": rec.created_at,
                "mime_type": rec.mime_type,
                "file_size_bytes": rec.file_size_bytes,
                "filename": rec.filename,
                "file_path": rec.file_path,
                "view_url": rec.view_url or rec.s3_url,  # Use local URL if available, fallback to S3
                "download_url": f"/api/webrtc/recordings/{rec.id}/download" if rec.id else None,
                "recording_type": "s3_recording"
            }
            formatted_recordings.append(recording_data)
        
        # Add local file recordings (from MeetingVideo table)
        for video in meeting_videos:
            recording_data = {
                "id": video.id,
                "claim_id": video.claim_id,
                "meeting_id": video.meeting_id,
                "user_id": video.user_id,
                "user_name": video.user_name,
                "video_format": video.video_format,
                "duration_sec": video.duration_seconds,
                "created_at": video.created_at,
                "mime_type": f"video/{video.video_format}",
                "file_size_bytes": video.file_size_bytes,
                "filename": video.filename,
                "file_path": video.file_path,
                "view_url": video.view_url,
                "download_url": f"/api/webrtc/recordings/{video.id}/download" if video.id else None,
                "recording_type": video.recording_type
            }
            formatted_recordings.append(recording_data)
        
        # Format location data
        location_data = None
        if location:
            location_data = {
                "id": location.id,
                "doctor_latitude": location.doctor_latitude,
                "doctor_longitude": location.doctor_longitude,
                "doctor_address": location.doctor_address,
                "doctor_location_timestamp": location.doctor_location_timestamp,
                "patient_latitude": location.patient_latitude,
                "patient_longitude": location.patient_longitude,
                "patient_address": location.patient_address,
                "patient_location_timestamp": location.patient_location_timestamp,
                "distance_km": location.distance_km,
                "status": location.status,
                "created_at": location.created_at,
                "updated_at": location.updated_at
            }

        return {
            "claim_id": claim_id,
            "images": formatted_images,
            "recordings": formatted_recordings,
            "location": location_data,
            "total_images": len(formatted_images),
            "total_recordings": len(formatted_recordings),
            "has_location": location is not None
        }
        
    except Exception as e:
        logger.error(f"Error getting media for claim {claim_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
# Get all media (images + recordings) by claim ID
@router.get("/claims/{claim_number}/pdf/download")
async def get_claim_media(
    claim_number: str,
    db: AsyncSession = Depends(get_session)
):
    """Get all media (images and recordings) for a specific claim"""
    try:
        # First, get the claim by claim_number to get the claim_id
        claim_result = await db.execute(select(models.Claim).where(models.Claim.claim_number == claim_number))
        claim = claim_result.scalar_one_or_none()
        
        if not claim:
            raise HTTPException(status_code=404, detail=f"Claim with number {claim_number} not found")
        
        claim_id = claim.id
        
        # Get images
        images_result = await db.execute(select(Images).where(Images.claim_id == claim_id))
        images = images_result.scalars().all()
        
        # Get recordings from both Recording and MeetingVideo tables
        recordings_result = await db.execute(select(models.Recording).where(models.Recording.claim_id == claim_id))
        recordings = recordings_result.scalars().all()
        
        # Get meeting videos (local file recordings)
        meeting_videos_result = await db.execute(select(models.MeetingVideo).where(models.MeetingVideo.claim_id == claim_id))
        meeting_videos = meeting_videos_result.scalars().all()
        
        # Get location data for this claim (get the first one if multiple exist)
        location_result = await db.execute(select(models.Location).where(models.Location.claim_id == claim_id).order_by(models.Location.created_at.desc()).limit(1))
        location = location_result.scalar_one_or_none()
        
        # Format images with view and download URLs (use database URLs if available)
        formatted_images = []
        for image in images:
            img_response = ImageCaptureResponse.from_orm(image)
            # Use database-stored view_url if available, otherwise use API endpoint
            img_response.view_url = image.view_url if image.view_url else f"/api/webrtc/images/{image.id}/view"
            img_response.download_url = f"/api/webrtc/images/{image.id}/download"
            # Convert to dictionary for PDF generation
            img_dict = {
                "id": img_response.id,
                "meeting_id": img_response.meeting_id,
                "claim_id": img_response.claim_id,
                "user_id": img_response.user_id,
                "user_name": img_response.user_name,
                "image_format": img_response.image_format,
                "image_type": img_response.image_type,
                "file_size_bytes": img_response.file_size_bytes,
                "captured_at": img_response.captured_at,
                "view_url": img_response.view_url,
                "download_url": img_response.download_url
            }
            formatted_images.append(img_dict)
        
        # Format recordings with both S3 and local file URLs
        formatted_recordings = []
        
        # Add S3 recordings (from Recording table)
        for rec in recordings:
            recording_data = {
                "id": rec.id,
                "claim_id": rec.claim_id,
                "s3_key": rec.s3_key,
                "s3_url": rec.s3_url,
                "duration_sec": rec.duration_sec,
                "created_at": rec.created_at,
                "mime_type": rec.mime_type,
                "file_size_bytes": rec.file_size_bytes,
                "filename": rec.filename,
                "file_path": rec.file_path,
                "view_url": rec.view_url or rec.s3_url,  # Use local URL if available, fallback to S3
                "download_url": f"/api/webrtc/recordings/{rec.id}/download" if rec.id else None,
                "recording_type": "s3_recording"
            }
            formatted_recordings.append(recording_data)
        
        # Add local file recordings (from MeetingVideo table)
        for video in meeting_videos:
            recording_data = {
                "id": video.id,
                "claim_id": video.claim_id,
                "meeting_id": video.meeting_id,
                "user_id": video.user_id,
                "user_name": video.user_name,
                "video_format": video.video_format,
                "duration_sec": video.duration_seconds,
                "created_at": video.created_at,
                "mime_type": f"video/{video.video_format}",
                "file_size_bytes": video.file_size_bytes,
                "filename": video.filename,
                "file_path": video.file_path,
                "view_url": video.view_url,
                "download_url": f"/api/webrtc/recordings/{video.id}/download" if video.id else None,
                "recording_type": video.recording_type
            }
            formatted_recordings.append(recording_data)
        
        # Format location data
        location_data = None
        if location:
            location_data = {
                "id": location.id,
                "doctor_latitude": location.doctor_latitude,
                "doctor_longitude": location.doctor_longitude,
                "doctor_address": location.doctor_address,
                "doctor_location_timestamp": location.doctor_location_timestamp,
                "patient_latitude": location.patient_latitude,
                "patient_longitude": location.patient_longitude,
                "patient_address": location.patient_address,
                "patient_location_timestamp": location.patient_location_timestamp,
                "distance_km": location.distance_km,
                "status": location.status,
                "created_at": location.created_at,
                "updated_at": location.updated_at
            }
            
        # Get claim details from ClaimDetails table
        claim_details_result = await db.execute(select(models.ClaimDetails).where(models.ClaimDetails.claim_number == claim_number))
        claim_details = claim_details_result.scalar_one_or_none()
        
        # Get the specific claim data that was found
        claim_data = {
            "id": claim.id,
            "claim_number": claim.claim_number,
            "patient_mobile": claim.patient_mobile,
            "hospital_city": claim.hospital_city,
            "hospital_state": claim.hospital_state,
            "language": claim.language,
            "status": claim.status,
            "created_at": claim.created_at,
            "user_id": claim.user_id
        }
        
        # Add detailed claim information if available
        if claim_details:
            claim_data.update({
                "patient_name": claim_details.patient_name,
                "doj": claim_details.doj,
                "patient_relationship": claim_details.patient_relationship,
                "mobile_number": claim_details.mobile_number,
                "insured_name": claim_details.insured_name,
                "product": claim_details.product,
                "hospital_name": claim_details.hospital_name,
                "hospital_location": claim_details.hospital_location,
                "age": claim_details.age,
                "diagnosis": claim_details.diagnosis,
                "date_of_admission": claim_details.date_of_admission,
                "date_of_discharge": claim_details.date_of_discharge,
                "policy_type": claim_details.policy_type,
                "employment_details": claim_details.employment_details,
                "informer_name": claim_details.informer_name,
                "informer_relation": claim_details.informer_relation,
                "patient_statement": claim_details.patient_statement,
                "current_status": claim_details.current_status,
                "claim_history": claim_details.claim_history,
                "other_health_insurance": claim_details.other_health_insurance,
                "treating_doctor": claim_details.treating_doctor,
                "advance_paid": claim_details.advance_paid,
                "room_type": claim_details.room_type,
                "icu_stay": claim_details.icu_stay,
                "tests_done": claim_details.tests_done,
                "treatments_given": claim_details.treatments_given,
                "previous_treatment": claim_details.previous_treatment,
                "past_hospitalizations": claim_details.past_hospitalizations,
                "past_surgery": claim_details.past_surgery,
                "covid_vaccination": claim_details.covid_vaccination,
                "social_habits": claim_details.social_habits,
                "patient_seen_on_call": claim_details.patient_seen_on_call,
                "iv_line_active": claim_details.iv_line_active,
                "patient_joined_on_time": claim_details.patient_joined_on_time,
                "final_assessment": claim_details.final_assessment,
                "conclusion_type": claim_details.conclusion_type
            })

        # Prepare data for PDF generation
        pdf_data = {
            "claim_number": claim_number,
            "claim_id": claim_id,
            "claim_data": claim_data,
            "images": formatted_images,
            "recordings": formatted_recordings,
            "location": location_data,
            "total_images": len(formatted_images),
            "total_recordings": len(formatted_recordings),
            "has_location": location is not None
        }
        
        # Generate PDF
        from app.services.pdf_generator import generate_webrtc_claim_pdf
        
        google_api_key = "AIzaSyBjCExT250iDt5eihZ9k3S-MDY234jWeoI"
        pdf_buffer = generate_webrtc_claim_pdf(pdf_data, google_api_key=google_api_key)
        
        # Return PDF as response
        from fastapi.responses import Response
        
        return Response(
            content=pdf_buffer.getvalue(),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=claim_{claim_number}_report.pdf"}
        )
        
    except Exception as e:
        logger.error(f"Error getting media for claim {claim_number}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# File management endpoints
@router.get("/claims/{claim_id}/files")
async def get_claim_files(claim_id: int):
    """Get all uploaded files for a specific claim"""
    try:
        files_info = video_upload_service.list_files_in_claim(claim_id)
        return files_info
        
    except Exception as e:
        logger.error(f"Error getting files for claim {claim_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/files/{relative_path:path}")
async def get_file_info(relative_path: str):
    """Get information about a specific file"""
    try:
        file_info = video_upload_service.get_file_info(relative_path)
        
        if not file_info:
            raise HTTPException(status_code=404, detail="File not found")
        
        return file_info
        
    except Exception as e:
        logger.error(f"Error getting file info for {relative_path}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/files/{relative_path:path}")
async def delete_file(relative_path: str):
    """Delete a specific file"""
    try:
        success = video_upload_service.delete_file(relative_path)
        
        if not success:
            raise HTTPException(status_code=404, detail="File not found or could not be deleted")
        
        return {"success": True, "message": f"File {relative_path} deleted successfully"}
        
    except Exception as e:
        logger.error(f"Error deleting file {relative_path}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Location endpoints
@router.post("/locations/save", response_model=LocationResponse)
async def save_location(
    location_data: LocationCreate,
    db: AsyncSession = Depends(get_session)
):
    """Save user location with claim_id"""
    try:
        import uuid
        from datetime import datetime
        
        # Check if location record already exists for this claim (get the most recent one)
        result = await db.execute(
            select(models.Location)
            .where(models.Location.claim_id == location_data.claim_id)
            .order_by(models.Location.created_at.desc())
            .limit(1)
        )
        existing_location = result.scalar_one_or_none()
        
        if existing_location:
            # Update existing record
            if location_data.user_role == "doctor":
                existing_location.doctor_latitude = location_data.latitude
                existing_location.doctor_longitude = location_data.longitude
                existing_location.doctor_address = location_data.address
                existing_location.doctor_location_accuracy = location_data.accuracy
                existing_location.doctor_location_timestamp = datetime.utcnow()
            else:  # patient
                existing_location.patient_latitude = location_data.latitude
                existing_location.patient_longitude = location_data.longitude
                existing_location.patient_address = location_data.address
                existing_location.patient_location_accuracy = location_data.accuracy
                existing_location.patient_location_timestamp = datetime.utcnow()
            
            existing_location.updated_at = datetime.utcnow()
            location = existing_location
        else:
            # Create new record
            location = models.Location(
                id=str(uuid.uuid4()),
                claim_id=location_data.claim_id,
                room_id=None,  # Set roomId to NULL to avoid foreign key constraint
                status="active",
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            
            # Set location data based on user role
            if location_data.user_role == "doctor":
                location.doctor_latitude = location_data.latitude
                location.doctor_longitude = location_data.longitude
                location.doctor_address = location_data.address
                location.doctor_location_accuracy = location_data.accuracy
                location.doctor_location_timestamp = datetime.utcnow()
            else:  # patient
                location.patient_latitude = location_data.latitude
                location.patient_longitude = location_data.longitude
                location.patient_address = location_data.address
                location.patient_location_accuracy = location_data.accuracy
                location.patient_location_timestamp = datetime.utcnow()
            
            db.add(location)
        
        await db.commit()
        await db.refresh(location)
        
        logger.info(f"Location saved: ID {location.id}, Claim {location_data.claim_id}, Role {location_data.user_role}")
        
        return LocationResponse.from_orm(location)
        
    except Exception as e:
        logger.error(f"Error saving location: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/claims/{claim_id_or_number}/locations", response_model=List[LocationResponse])
async def get_claim_locations(
    claim_id_or_number: Union[int, str],
    db: AsyncSession = Depends(get_session)
):
    """Get all locations for a specific claim (supports both ID and claim number)"""
    try:
        # First, resolve the claim to get its numeric ID
        from app.db.models import Claim
        
        # Check if it's a numeric ID or alphanumeric claim number
        if isinstance(claim_id_or_number, int) or (isinstance(claim_id_or_number, str) and claim_id_or_number.isdigit() and len(claim_id_or_number) <= 5):
            # It's a numeric ID
            claim_id = int(claim_id_or_number)
            claim_result = await db.execute(select(Claim).where(Claim.id == claim_id))
        else:
            # It's an alphanumeric claim number
            claim_result = await db.execute(select(Claim).where(Claim.claim_number == claim_id_or_number))
        
        claim = claim_result.scalar_one_or_none()
        if not claim:
            raise HTTPException(status_code=404, detail=f"Claim not found: {claim_id_or_number}")
        
        claim_id = claim.id
        
        result = await db.execute(select(models.Location).where(models.Location.claim_id == claim_id))
        locations = result.scalars().all()
        
        return [
            LocationResponse.from_orm(location)
            for location in locations
        ]
        
    except Exception as e:
        logger.error(f"Error getting locations for claim {claim_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/claims/{claim_id}/locations/doctor", response_model=LocationResponse)
async def get_doctor_location(
    claim_id: int,
    db: AsyncSession = Depends(get_session)
):
    """Get doctor location for a specific claim"""
    try:
        result = await db.execute(
            select(models.Location)
            .where(models.Location.claim_id == claim_id)
            .where(models.Location.doctor_latitude.isnot(None))
        )
        location = result.scalar_one_or_none()
        
        if not location:
            raise HTTPException(status_code=404, detail="Doctor location not found for this claim")
        
        return LocationResponse.from_orm(location)
        
    except Exception as e:
        logger.error(f"Error getting doctor location for claim {claim_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/claims/{claim_id}/locations/patient", response_model=LocationResponse)
async def get_patient_location(
    claim_id: int,
    db: AsyncSession = Depends(get_session)
):
    """Get patient location for a specific claim"""
    try:
        result = await db.execute(
            select(models.Location)
            .where(models.Location.claim_id == claim_id)
            .where(models.Location.patient_latitude.isnot(None))
        )
        location = result.scalar_one_or_none()
        
        if not location:
            raise HTTPException(status_code=404, detail="Patient location not found for this claim")
        
        return LocationResponse.from_orm(location)
        
    except Exception as e:
        logger.error(f"Error getting patient location for claim {claim_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/claims/{claim_number}/status")
async def get_claim_status(
    claim_number: str,
    db: AsyncSession = Depends(get_session)
):
    """
    Get claim status to check if video call was completed
    """
    try:
        logger.info(f"Getting claim status for claim {claim_number}")
        
        # Get the claim by claim_number
        claim_result = await db.execute(select(models.Claim).where(models.Claim.claim_number == claim_number))
        claim = claim_result.scalar_one_or_none()
        
        if not claim:
            raise HTTPException(status_code=404, detail=f"Claim with number {claim_number} not found")
        
        return {
            "claim_number": claim_number,
            "claim_id": claim.id,
            "status": claim.status,
            "created_at": claim.created_at
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting claim status for {claim_number}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/claims/{claim_number}/status")
async def update_claim_status(
    claim_number: str,
    status_data: dict,
    db: AsyncSession = Depends(get_session)
):
    """
    Update claim status when video call ends
    """
    try:
        logger.info(f"Updating claim status for claim {claim_number}: {status_data}")
        
        # Get the claim by claim_number
        claim_result = await db.execute(select(models.Claim).where(models.Claim.claim_number == claim_number))
        claim = claim_result.scalar_one_or_none()
        
        if not claim:
            raise HTTPException(status_code=404, detail=f"Claim with number {claim_number} not found")
        
        # Update claim status
        new_status = status_data.get('status', 'call_completed')
        claim.status = new_status
        
        await db.commit()
        await db.refresh(claim)
        
        logger.info(f"Successfully updated claim {claim_number} status to {new_status}")
        
        return {
            "message": f"Claim status updated successfully",
            "claim_number": claim_number,
            "claim_id": claim.id,
            "new_status": new_status,
            "created_at": claim.created_at
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating claim status for {claim_number}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Start cleanup task when module loads
# asyncio.create_task(cleanup_old_meetings())
