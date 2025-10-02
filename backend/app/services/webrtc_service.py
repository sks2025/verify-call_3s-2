"""
WebRTC Service for managing meetings and participants
"""

import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import and_, desc, select
from app.db.models import WebRTCMeeting, WebRTCParticipant, WebRTCChatMessage, WebRTCConnectionLog
from app.db.schemas import (
    WebRTCMeetingCreate, 
    WebRTCMeetingResponse,
    WebRTCParticipantResponse,
    WebRTCChatMessageResponse,
    WebRTCJoinRequest
)
import logging

logger = logging.getLogger(__name__)

class WebRTCService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_meeting(self, meeting_data: WebRTCMeetingCreate) -> WebRTCMeetingResponse:
        """Create a new WebRTC meeting"""
        try:
            # Generate unique meeting ID
            meeting_id = str(uuid.uuid4())[:8]
            
            # Create meeting record
            meeting = WebRTCMeeting(
                meeting_id=meeting_id,
                meeting_name=meeting_data.meeting_name or f"Meeting {meeting_id}",
                created_by=meeting_data.user_name,
                created_by_email=meeting_data.user_email,
                is_private=meeting_data.is_private,
                max_participants=meeting_data.max_participants,
                status="active"
            )
            
            self.db.add(meeting)
            await self.db.commit()
            await self.db.refresh(meeting)
            
            logger.info(f"Created meeting {meeting_id} by {meeting_data.user_name}")
            
            return WebRTCMeetingResponse.from_orm(meeting)
            
        except Exception as e:
            logger.error(f"Error creating meeting: {e}")
            await self.db.rollback()
            raise

    async def get_meeting(self, meeting_id: str) -> Optional[WebRTCMeetingResponse]:
        """Get meeting by ID"""
        try:
            result = await self.db.execute(
                select(WebRTCMeeting).filter(WebRTCMeeting.meeting_id == meeting_id)
            )
            meeting = result.scalar_one_or_none()
            
            if meeting:
                return WebRTCMeetingResponse.from_orm(meeting)
            return None
            
        except Exception as e:
            logger.error(f"Error getting meeting {meeting_id}: {e}")
            return None

    async def join_meeting(self, join_data: WebRTCJoinRequest, user_id: str, ip_address: Optional[str] = None) -> WebRTCParticipantResponse:
        """Join a meeting"""
        try:
            # Check if meeting exists
            result = await self.db.execute(
                select(WebRTCMeeting).filter(WebRTCMeeting.meeting_id == join_data.meeting_id)
            )
            meeting = result.scalar_one_or_none()
            
            if not meeting:
                raise ValueError(f"Meeting {join_data.meeting_id} not found")
            
            # Check if user is already a participant
            result = await self.db.execute(
                select(WebRTCParticipant).filter(
                    and_(
                        WebRTCParticipant.meeting_id == join_data.meeting_id,
                        WebRTCParticipant.user_id == user_id
                    )
                )
            )
            existing_participant = result.scalar_one_or_none()
            
            if existing_participant:
                # Update existing participant
                existing_participant.is_connected = True
                existing_participant.joined_at = datetime.utcnow()
                existing_participant.ip_address = ip_address
                participant = existing_participant
            else:
                # Create new participant
                participant = WebRTCParticipant(
                    meeting_id=join_data.meeting_id,
                    user_id=user_id,
                    user_name=join_data.user_name,
                    user_email=join_data.user_email,
                    is_moderator=join_data.is_moderator,
                    is_connected=True,
                    ip_address=ip_address
                )
                self.db.add(participant)
            
            await self.db.commit()
            await self.db.refresh(participant)
            
            logger.info(f"User {user_id} joined meeting {join_data.meeting_id}")
            
            return WebRTCParticipantResponse.from_orm(participant)
            
        except Exception as e:
            logger.error(f"Error joining meeting: {e}")
            await self.db.rollback()
            raise

    async def leave_meeting(self, meeting_id: str, user_id: str) -> bool:
        """Leave a meeting"""
        try:
            result = await self.db.execute(
                select(WebRTCParticipant).filter(
                    and_(
                        WebRTCParticipant.meeting_id == meeting_id,
                        WebRTCParticipant.user_id == user_id
                    )
                )
            )
            participant = result.scalar_one_or_none()
            
            if participant:
                participant.is_connected = False
                participant.left_at = datetime.utcnow()
                await self.db.commit()
                logger.info(f"User {user_id} left meeting {meeting_id}")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Error leaving meeting: {e}")
            await self.db.rollback()
            return False

    async def get_meeting_participants(self, meeting_id: str) -> List[WebRTCParticipantResponse]:
        """Get all participants in a meeting"""
        try:
            result = await self.db.execute(
                select(WebRTCParticipant).filter(WebRTCParticipant.meeting_id == meeting_id)
            )
            participants = result.scalars().all()
            
            return [WebRTCParticipantResponse.from_orm(p) for p in participants]
            
        except Exception as e:
            logger.error(f"Error getting participants: {e}")
            return []

    async def get_active_participants(self, meeting_id: str) -> List[WebRTCParticipantResponse]:
        """Get active participants in a meeting"""
        try:
            result = await self.db.execute(
                select(WebRTCParticipant).filter(
                    and_(
                        WebRTCParticipant.meeting_id == meeting_id,
                        WebRTCParticipant.is_connected == True
                    )
                )
            )
            participants = result.scalars().all()
            
            return [WebRTCParticipantResponse.from_orm(p) for p in participants]
            
        except Exception as e:
            logger.error(f"Error getting active participants: {e}")
            return []

    async def save_chat_message(self, meeting_id: str, user_id: str, user_name: str, message: str, message_type: str = "text") -> WebRTCChatMessageResponse:
        """Save a chat message"""
        try:
            chat_message = WebRTCChatMessage(
                meeting_id=meeting_id,
                user_id=user_id,
                user_name=user_name,
                message=message,
                message_type=message_type
            )
            
            self.db.add(chat_message)
            await self.db.commit()
            await self.db.refresh(chat_message)
            
            return WebRTCChatMessageResponse.from_orm(chat_message)
            
        except Exception as e:
            logger.error(f"Error saving chat message: {e}")
            await self.db.rollback()
            raise

    async def get_chat_messages(self, meeting_id: str, limit: int = 50) -> List[WebRTCChatMessageResponse]:
        """Get chat messages for a meeting"""
        try:
            result = await self.db.execute(
                select(WebRTCChatMessage)
                .filter(WebRTCChatMessage.meeting_id == meeting_id)
                .order_by(desc(WebRTCChatMessage.timestamp))
                .limit(limit)
            )
            messages = result.scalars().all()
            
            return [WebRTCChatMessageResponse.from_orm(m) for m in reversed(messages)]
            
        except Exception as e:
            logger.error(f"Error getting chat messages: {e}")
            return []

    async def end_meeting(self, meeting_id: str, ended_by: str = "system") -> bool:
        """End a meeting"""
        try:
            result = await self.db.execute(
                select(WebRTCMeeting).filter(WebRTCMeeting.meeting_id == meeting_id)
            )
            meeting = result.scalar_one_or_none()
            
            if meeting:
                meeting.status = "ended"
                meeting.ended_at = datetime.utcnow()
                
                # Disconnect all participants
                result = await self.db.execute(
                    select(WebRTCParticipant).filter(
                        and_(
                            WebRTCParticipant.meeting_id == meeting_id,
                            WebRTCParticipant.is_connected == True
                        )
                    )
                )
                participants = result.scalars().all()
                
                for participant in participants:
                    participant.is_connected = False
                    participant.left_at = datetime.utcnow()
                
                await self.db.commit()
                logger.info(f"Meeting {meeting_id} ended by {ended_by}")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Error ending meeting: {e}")
            await self.db.rollback()
            return False

    async def log_connection_event(self, meeting_id: str, user_id: str, event_type: str, event_data: Optional[Dict] = None, ip_address: Optional[str] = None, user_agent: Optional[str] = None):
        """Log WebRTC connection events"""
        try:
            log_entry = WebRTCConnectionLog(
                meeting_id=meeting_id,
                user_id=user_id,
                event_type=event_type,
                event_data=json.dumps(event_data) if event_data else None,
                ip_address=ip_address,
                user_agent=user_agent
            )
            
            self.db.add(log_entry)
            await self.db.commit()
            
        except Exception as e:
            logger.error(f"Error logging connection event: {e}")
            await self.db.rollback()

    async def get_meeting_stats(self, meeting_id: str) -> Dict[str, Any]:
        """Get meeting statistics"""
        try:
            # Get meeting info
            result = await self.db.execute(
                select(WebRTCMeeting).filter(WebRTCMeeting.meeting_id == meeting_id)
            )
            meeting = result.scalar_one_or_none()
            
            if not meeting:
                return {}
            
            # Get participant counts
            result = await self.db.execute(
                select(WebRTCParticipant).filter(WebRTCParticipant.meeting_id == meeting_id)
            )
            total_participants = len(result.scalars().all())
            
            result = await self.db.execute(
                select(WebRTCParticipant).filter(
                    and_(
                        WebRTCParticipant.meeting_id == meeting_id,
                        WebRTCParticipant.is_connected == True
                    )
                )
            )
            active_participants = len(result.scalars().all())
            
            # Get chat message count
            result = await self.db.execute(
                select(WebRTCChatMessage).filter(WebRTCChatMessage.meeting_id == meeting_id)
            )
            chat_messages = len(result.scalars().all())
            
            return {
                "meeting_id": meeting_id,
                "meeting_name": meeting.meeting_name,
                "status": meeting.status,
                "started_at": meeting.started_at,
                "ended_at": meeting.ended_at,
                "total_participants": total_participants,
                "active_participants": active_participants,
                "chat_messages": chat_messages,
                "duration_minutes": meeting.duration_minutes
            }
            
        except Exception as e:
            logger.error(f"Error getting meeting stats: {e}")
            return {}

    async def cleanup_old_meetings(self, days_old: int = 30):
        """Clean up old meetings and related data"""
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days_old)
            
            # Find old meetings
            result = await self.db.execute(
                select(WebRTCMeeting).filter(
                    and_(
                        WebRTCMeeting.status == "ended",
                        WebRTCMeeting.ended_at < cutoff_date
                    )
                )
            )
            old_meetings = result.scalars().all()
            
            for meeting in old_meetings:
                # Delete related data
                await self.db.execute(
                    select(WebRTCChatMessage).filter(WebRTCChatMessage.meeting_id == meeting.meeting_id)
                )
                await self.db.execute(
                    select(WebRTCConnectionLog).filter(WebRTCConnectionLog.meeting_id == meeting.meeting_id)
                )
                await self.db.execute(
                    select(WebRTCParticipant).filter(WebRTCParticipant.meeting_id == meeting.meeting_id)
                )
                
                # Delete meeting
                await self.db.delete(meeting)
            
            await self.db.commit()
            logger.info(f"Cleaned up {len(old_meetings)} old meetings")
            
        except Exception as e:
            logger.error(f"Error cleaning up old meetings: {e}")
            await self.db.rollback()

    async def get_user_meetings(self, user_email: str, limit: int = 10) -> List[WebRTCMeetingResponse]:
        """Get meetings created by a user"""
        try:
            result = await self.db.execute(
                select(WebRTCMeeting)
                .filter(WebRTCMeeting.created_by_email == user_email)
                .order_by(desc(WebRTCMeeting.started_at))
                .limit(limit)
            )
            meetings = result.scalars().all()
            
            return [WebRTCMeetingResponse.from_orm(m) for m in meetings]
            
        except Exception as e:
            logger.error(f"Error getting user meetings: {e}")
            return []