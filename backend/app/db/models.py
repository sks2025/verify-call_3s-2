from sqlalchemy.orm import declarative_base, Mapped, mapped_column, relationship
from sqlalchemy import String, Text, Integer, BigInteger, DateTime, Float, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20), default="user")  # "user" or "admin"
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class Claim(Base):
    __tablename__ = "claims"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    claim_number: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    patient_mobile: Mapped[str] = mapped_column(String(20))
    hospital_city: Mapped[str] = mapped_column(String(100))
    hospital_state: Mapped[str] = mapped_column(String(10))
    language: Mapped[str] = mapped_column(String(50))
    status: Mapped[str] = mapped_column(String(20), default="open")
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user: Mapped[User] = relationship("User")
    meetings: Mapped[list["Meeting"]] = relationship("Meeting", back_populates="claim")

class FormSubmission(Base):
    __tablename__ = "form_submissions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(255), index=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Geo fields (from client)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    geo_accuracy_m: Mapped[float | None] = mapped_column(Float, nullable=True)
    captured_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Link to claim
    claim_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("claims.id"), nullable=True)
    claim: Mapped[Claim | None] = relationship("Claim")

class Meeting(Base):
    __tablename__ = "meetings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    room_name: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    session_id: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    claim_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("claims.id"), nullable=True)
    patient_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    procedure: Mapped[str | None] = mapped_column(String(200), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="pending")  # pending, active, completed
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Relationships
    claim: Mapped[Claim | None] = relationship("Claim", back_populates="meetings")
    recordings: Mapped[list["Recording"]] = relationship("Recording", back_populates="meeting")

class Recording(Base):
    __tablename__ = "recordings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    meeting_id: Mapped[int | None] = mapped_column(ForeignKey("meetings.id"), nullable=True)
    claim_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("claims.id"), nullable=True, index=True)
    s3_key: Mapped[str] = mapped_column(String(512))
    s3_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    mime_type: Mapped[str] = mapped_column(String(120))
    duration_sec: Mapped[int | None] = mapped_column(Integer, nullable=True)
    
    # Local file URLs (for files saved locally)
    view_url: Mapped[str | None] = mapped_column(Text, nullable=True)  # Full URL to view the recording
    file_path: Mapped[str | None] = mapped_column(Text, nullable=True)  # Relative path to the file
    filename: Mapped[str | None] = mapped_column(String(255), nullable=True)  # Original filename
    file_size_bytes: Mapped[int | None] = mapped_column(Integer, nullable=True)  # File size in bytes

    # Geo snapshot at start of recording (optional)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    geo_accuracy_m: Mapped[float | None] = mapped_column(Float, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    meeting: Mapped[Meeting | None] = relationship("Meeting", back_populates="recordings")
    claim: Mapped[Claim | None] = relationship("Claim")

class ClaimDetails(Base):
    __tablename__ = "claim_details"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    claim_number: Mapped[str] = mapped_column(ForeignKey("claims.claim_number"), nullable=True)

    # Basic Information
    patient_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    doj: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    patient_relationship: Mapped[str | None] = mapped_column(String(50), nullable=True)
    mobile_number: Mapped[str | None] = mapped_column(String(20), nullable=True)
    insured_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    product: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Hospital Information
    hospital_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    hospital_location: Mapped[str | None] = mapped_column(String(100), nullable=True)
    age: Mapped[int | None] = mapped_column(Integer, nullable=True)
    diagnosis: Mapped[str | None] = mapped_column(Text, nullable=True)
    date_of_admission: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    date_of_discharge: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Policy and Employment
    policy_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    employment_details: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Informer Details
    informer_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    informer_relation: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # Patient and Claim Details
    patient_statement: Mapped[str | None] = mapped_column(Text, nullable=True)
    current_status: Mapped[str | None] = mapped_column(String(50), nullable=True)
    claim_history: Mapped[str | None] = mapped_column(Text, nullable=True)
    other_health_insurance: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Medical Details
    treating_doctor: Mapped[str | None] = mapped_column(String(100), nullable=True)
    advance_paid: Mapped[str | None] = mapped_column(String(50), nullable=True)
    room_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    icu_stay: Mapped[str | None] = mapped_column(String(50), nullable=True)
    tests_done: Mapped[str | None] = mapped_column(Text, nullable=True)
    treatments_given: Mapped[str | None] = mapped_column(Text, nullable=True)
    previous_treatment: Mapped[str | None] = mapped_column(Text, nullable=True)
    past_hospitalizations: Mapped[str | None] = mapped_column(Text, nullable=True)
    past_surgery: Mapped[str | None] = mapped_column(Text, nullable=True)
    covid_vaccination: Mapped[str | None] = mapped_column(String(50), nullable=True)
    social_habits: Mapped[str | None] = mapped_column(Text, nullable=True)
    patient_seen_on_call: Mapped[str | None] = mapped_column(String(50), nullable=True)
    iv_line_active: Mapped[str | None] = mapped_column(String(50), nullable=True)
    patient_joined_on_time: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # Assessment and Verification
    final_assessment: Mapped[str | None] = mapped_column(Text, nullable=True)
    conclusion_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    case_received_date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    vi_completed_date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    investigating_doctor: Mapped[str | None] = mapped_column(String(100), nullable=True)
    match_score: Mapped[str | None] = mapped_column(String(50), nullable=True)
    geo_location: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Document URLs
    aadhar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    claim: Mapped[Claim] = relationship("Claim", foreign_keys=[claim_number])

class ClaimProgress(Base):
    __tablename__ = "claim_progress"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    claim_number: Mapped[str] = mapped_column(String(100), ForeignKey("claims.claim_number"), nullable=True)
    current_step: Mapped[int] = mapped_column(Integer, default=1)
    completed_steps: Mapped[str] = mapped_column(Text, default="[]")
    session_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    last_updated: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    step1_data: Mapped[str | None] = mapped_column(Text, nullable=True)
    step2_data: Mapped[str | None] = mapped_column(Text, nullable=True)
    step3_data: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Relationships
    claim: Mapped[Claim] = relationship("Claim", foreign_keys=[claim_number])

# Media-related models (placeholders for now)
class MediaRecordings(Base):
    __tablename__ = "media_recordings"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    claim_number: Mapped[str | None] = mapped_column(String(100), nullable=True)
    recording_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class MediaSignatures(Base):
    __tablename__ = "media_signatures"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    claim_number: Mapped[str | None] = mapped_column(String(100), nullable=True)
    signature_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class MediaImages(Base):
    __tablename__ = "media_images"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    claim_number: Mapped[str | None] = mapped_column(String(100), nullable=True)
    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class MediaLocationData(Base):
    __tablename__ = "media_location_data"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    claim_number: Mapped[str | None] = mapped_column(String(100), nullable=True)
    
    # Patient location data
    patient_latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    patient_longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    patient_address: Mapped[str | None] = mapped_column(Text, nullable=True)
    patient_timestamp: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    patient_accuracy: Mapped[float | None] = mapped_column(Float, nullable=True)
    
    # Doctor location data
    doctor_latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    doctor_longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    doctor_address: Mapped[str | None] = mapped_column(Text, nullable=True)
    doctor_timestamp: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    doctor_accuracy: Mapped[float | None] = mapped_column(Float, nullable=True)
    
    # Distance data
    distance_kilometers: Mapped[float | None] = mapped_column(Float, nullable=True)
    distance_miles: Mapped[float | None] = mapped_column(Float, nullable=True)
    
    # Status and timestamps
    status: Mapped[str | None] = mapped_column(String(50), nullable=True)
    captured_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    last_updated: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

# WebRTC Meeting Models
class WebRTCMeeting(Base):
    __tablename__ = "webrtc_meetings"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    meeting_id: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    meeting_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    created_by: Mapped[str] = mapped_column(String(100))
    created_by_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_private: Mapped[bool] = mapped_column(Boolean, default=False)
    status: Mapped[str] = mapped_column(String(20), default="active")  # active, ended, expired
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    max_participants: Mapped[int] = mapped_column(Integer, default=10)
    duration_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    
    # Relationships
    participants: Mapped[list["WebRTCParticipant"]] = relationship("WebRTCParticipant", back_populates="meeting")
    chat_messages: Mapped[list["WebRTCChatMessage"]] = relationship("WebRTCChatMessage", back_populates="meeting")

class WebRTCParticipant(Base):
    __tablename__ = "webrtc_participants"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    meeting_id: Mapped[str] = mapped_column(String(50), ForeignKey("webrtc_meetings.meeting_id"))
    user_id: Mapped[str] = mapped_column(String(100), index=True)
    user_name: Mapped[str] = mapped_column(String(100))
    user_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_moderator: Mapped[bool] = mapped_column(Boolean, default=False)
    is_connected: Mapped[bool] = mapped_column(Boolean, default=True)
    joined_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    left_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    connection_duration: Mapped[int | None] = mapped_column(Integer, nullable=True)  # in seconds
    device_info: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON string
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)
    
    # Relationships
    meeting: Mapped[WebRTCMeeting] = relationship("WebRTCMeeting", back_populates="participants")

class WebRTCChatMessage(Base):
    __tablename__ = "webrtc_chat_messages"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    meeting_id: Mapped[str] = mapped_column(String(50), ForeignKey("webrtc_meetings.meeting_id"))
    user_id: Mapped[str] = mapped_column(String(100))
    user_name: Mapped[str] = mapped_column(String(100))
    message: Mapped[str] = mapped_column(Text)
    message_type: Mapped[str] = mapped_column(String(20), default="text")  # text, system, file
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Relationships
    meeting: Mapped[WebRTCMeeting] = relationship("WebRTCMeeting", back_populates="chat_messages")

class WebRTCConnectionLog(Base):
    __tablename__ = "webrtc_connection_logs"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    meeting_id: Mapped[str] = mapped_column(String(50), ForeignKey("webrtc_meetings.meeting_id"))
    user_id: Mapped[str] = mapped_column(String(100))
    event_type: Mapped[str] = mapped_column(String(50))  # connect, disconnect, error
    event_data: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON string
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(Text, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Relationships
    meeting: Mapped[WebRTCMeeting] = relationship("WebRTCMeeting")

class MeetingVideo(Base):
    __tablename__ = "meetingvideos"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    meeting_id: Mapped[str] = mapped_column(String(50), ForeignKey("webrtc_meetings.meeting_id"))
    claim_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("claims.id"), nullable=True, index=True)
    user_id: Mapped[str] = mapped_column(String(100), index=True)
    user_name: Mapped[str] = mapped_column(String(100))
    video_data: Mapped[str] = mapped_column(Text)  # Base64 encoded video data
    video_format: Mapped[str] = mapped_column(String(20), default="webm")  # webm, mp4, etc.
    duration_seconds: Mapped[float | None] = mapped_column(Float, nullable=True)
    file_size_bytes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    recording_type: Mapped[str] = mapped_column(String(20), default="screen")  # screen, camera, both
    view_url: Mapped[str | None] = mapped_column(Text, nullable=True)  # Path to the saved video file
    file_path: Mapped[str | None] = mapped_column(Text, nullable=True)  # Relative path to the file
    filename: Mapped[str | None] = mapped_column(String(255), nullable=True)  # Original filename
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Relationships
    meeting: Mapped[WebRTCMeeting] = relationship("WebRTCMeeting")
    claim: Mapped[Claim | None] = relationship("Claim")

class Images(Base):
    __tablename__ = "images"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    meeting_id: Mapped[str] = mapped_column(String(50), ForeignKey("webrtc_meetings.meeting_id"))
    claim_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("claims.id"), nullable=True, index=True)
    user_id: Mapped[str] = mapped_column(String(100), index=True)
    user_name: Mapped[str] = mapped_column(String(100))
    image_data: Mapped[str] = mapped_column(Text)  # Base64 encoded image data
    image_format: Mapped[str] = mapped_column(String(20), default="png")  # png, jpg, etc.
    image_type: Mapped[str] = mapped_column(String(20), default="screenshot")  # screenshot, selfie, etc.
    file_size_bytes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    view_url: Mapped[str | None] = mapped_column(Text, nullable=True)  # Path to the saved image file
    file_path: Mapped[str | None] = mapped_column(Text, nullable=True)  # Relative path to the file
    filename: Mapped[str | None] = mapped_column(String(255), nullable=True)  # Original filename
    captured_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Relationships
    meeting: Mapped[WebRTCMeeting] = relationship("WebRTCMeeting")
    claim: Mapped[Claim | None] = relationship("Claim")

class Location(Base):
    __tablename__ = "locations"
    
    id: Mapped[str] = mapped_column("id", UUID(as_uuid=False), primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    room_id: Mapped[str | None] = mapped_column("roomId", UUID(as_uuid=False), nullable=True)
    claim_id: Mapped[int | None] = mapped_column("claim_id", BigInteger, ForeignKey("claims.id"), nullable=True, index=True)
    patient_latitude: Mapped[float | None] = mapped_column("patientLatitude", Float, nullable=True)
    patient_longitude: Mapped[float | None] = mapped_column("patientLongitude", Float, nullable=True)
    patient_address: Mapped[str | None] = mapped_column("patientAddress", Text, nullable=True)
    patient_location_timestamp: Mapped[datetime | None] = mapped_column("patientLocationTimestamp", DateTime, nullable=True)
    patient_location_accuracy: Mapped[float | None] = mapped_column("patientLocationAccuracy", Float, nullable=True)
    doctor_latitude: Mapped[float | None] = mapped_column("doctorLatitude", Float, nullable=True)
    doctor_longitude: Mapped[float | None] = mapped_column("doctorLongitude", Float, nullable=True)
    doctor_address: Mapped[str | None] = mapped_column("doctorAddress", Text, nullable=True)
    doctor_location_timestamp: Mapped[datetime | None] = mapped_column("doctorLocationTimestamp", DateTime, nullable=True)
    doctor_location_accuracy: Mapped[float | None] = mapped_column("doctorLocationAccuracy", Float, nullable=True)
    distance_km: Mapped[float | None] = mapped_column("distanceKm", Float, nullable=True)
    status: Mapped[str | None] = mapped_column("status", String, nullable=True)
    created_at: Mapped[datetime | None] = mapped_column("createdAt", DateTime, nullable=True)
    updated_at: Mapped[datetime | None] = mapped_column("updatedAt", DateTime, nullable=True)
    
    # Relationships
    claim: Mapped[Claim | None] = relationship("Claim")