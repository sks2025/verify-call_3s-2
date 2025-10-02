from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# Authentication schemas
class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    role: str
    is_active: bool

class AuthResponse(BaseModel):
    message: str
    user: UserResponse
    access_token: str

# Claims schemas
class ClaimCreate(BaseModel):
    claim_number: str
    patient_mobile: str
    hospital_city: str
    hospital_state: str
    language: str

class ClaimResponse(BaseModel):
    id: int
    claim_number: str
    patient_mobile: str
    hospital_city: str
    hospital_state: str
    language: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

# Form schemas
class FormIn(BaseModel):
    full_name: str
    email: EmailStr
    notes: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    geo_accuracy_m: float | None = None

class FormOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    notes: str | None
    latitude: float | None
    longitude: float | None
    geo_accuracy_m: float | None
    captured_at: datetime

    class Config:
        from_attributes = True

# Meeting schemas
class NewRoomOut(BaseModel):
    roomName: str
    domain: str
    jwt: str | None = None

class MeetingRequest(BaseModel):
    claim_id: str
    patient_name: str
    procedure: str

class MeetingResponse(BaseModel):
    success: bool
    session_id: str
    room_url: str
    message: str | None = None

# Video Call schemas
class VideoCallRequest(BaseModel):
    claimId: str
    patientName: Optional[str] = None
    procedure: Optional[str] = None

class VideoCallResponse(BaseModel):
    success: bool
    sessionId: str
    roomName: str
    roomUrl: str
    patientUrl: str
    smsSent: bool = False
    message: str

class VideoCallStatusResponse(BaseModel):
    sessionId: str
    status: str
    roomName: str
    createdAt: datetime
    patientName: Optional[str] = None
    procedure: Optional[str] = None

# Recording schemas
class RecordingWebhookRequest(BaseModel):
    room_name: str
    s3_key: Optional[str] = None
    duration_sec: Optional[int] = None

class RecordingResponse(BaseModel):
    id: int
    meeting_id: Optional[int] = None
    claim_id: Optional[int] = None
    s3_key: str
    s3_url: Optional[str] = None
    mime_type: str
    duration_sec: Optional[int] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    geo_accuracy_m: Optional[float] = None
    created_at: datetime
    
    # Local file URLs (for files saved locally)
    view_url: Optional[str] = None  # Full URL to view the recording
    file_path: Optional[str] = None  # Relative path to the file
    filename: Optional[str] = None  # Original filename
    file_size_bytes: Optional[int] = None  # File size in bytes
    download_url: Optional[str] = None  # URL to download the recording

    class Config:
        from_attributes = True

# SMS schemas
class SMSSendRequest(BaseModel):
    phone_number: str
    message: str
    claim_id: Optional[str] = None

# Email schemas
class EmailRequest(BaseModel):
    to: EmailStr | None = None  # override default EMAIL_TO if needed

# Claim Details schemas
class ClaimDetailsCreate(BaseModel):
    patient_name: str | None = None
    doj: str | None = None
    patient_relationship: str | None = None
    mobile_number: str | None = None
    insured_name: str | None = None
    product: str | None = None
    hospital_name: str | None = None
    hospital_location: str | None = None
    age: int | None = None
    diagnosis: str | None = None
    date_of_admission: str | None = None
    date_of_discharge: str | None = None
    policy_type: str | None = None
    employment_details: str | None = None
    informer_name: str | None = None
    informer_relation: str | None = None
    patient_statement: str | None = None
    current_status: str | None = None
    claim_history: str | None = None
    other_health_insurance: str | None = None
    treating_doctor: str | None = None
    advance_paid: str | None = None
    room_type: str | None = None
    icu_stay: str | None = None
    tests_done: str | None = None
    treatments_given: str | None = None
    previous_treatment: str | None = None
    past_hospitalizations: str | None = None
    past_surgery: str | None = None
    covid_vaccination: str | None = None
    social_habits: str | None = None
    patient_seen_on_call: str | None = None
    iv_line_active: str | None = None
    patient_joined_on_time: str | None = None
    final_assessment: str | None = None
    conclusion_type: str | None = None
    case_received_date: str | None = None
    vi_completed_date: str | None = None
    investigating_doctor: str | None = None
    match_score: str | None = None
    geo_location: str | None = None
    aadhar_url: str | None = None

# Progress tracking schemas
class ClaimProgressCreate(BaseModel):
    current_step: int = 1
    completed_steps: List[int] = []
    session_id: str | None = None
    step1_data: dict | None = None  # Video call data
    step2_data: dict | None = None  # Claim details form data
    step3_data: dict | None = None  # Final submission data

class ClaimProgressResponse(BaseModel):
    id: int
    claim_number: str
    current_step: int
    completed_steps: List[int]
    session_id: str | None
    last_updated: datetime
    step1_data: dict | None = None  # Video call data
    step2_data: dict | None = None  # Claim details form data
    step3_data: dict | None = None  # Final submission data

    class Config:
        from_attributes = True

# Admin-specific schemas
class AdminCreate(BaseModel):
    email: EmailStr
    password: str
    admin_code: str  # Special code to verify admin signup

class AdminLogin(BaseModel):
    email: EmailStr
    password: str

class AdminResponse(BaseModel):
    id: int
    email: str
    role: str
    is_active: bool

class AdminAuthResponse(BaseModel):
    message: str
    admin: AdminResponse
    access_token: str

# WebRTC Meeting schemas
class WebRTCMeetingCreate(BaseModel):
    meeting_name: Optional[str] = None
    user_name: str
    user_email: Optional[str] = None
    is_private: bool = False
    max_participants: int = 10

class WebRTCMeetingResponse(BaseModel):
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

    class Config:
        from_attributes = True

class WebRTCParticipantResponse(BaseModel):
    id: int
    user_id: str
    user_name: str
    user_email: Optional[str]
    is_moderator: bool
    is_connected: bool
    joined_at: datetime
    left_at: Optional[datetime]
    connection_duration: Optional[int]
    device_info: Optional[str]
    ip_address: Optional[str]

    class Config:
        from_attributes = True

class WebRTCChatMessageResponse(BaseModel):
    id: int
    user_id: str
    user_name: str
    message: str
    message_type: str
    created_at: datetime

    class Config:
        from_attributes = True

class WebRTCMeetingInfo(BaseModel):
    meeting_id: str
    meeting_name: Optional[str]
    participants: List[WebRTCParticipantResponse]
    created_at: datetime
    is_active: bool
    participant_count: int

class WebRTCJoinRequest(BaseModel):
    meeting_id: str
    user_name: str
    user_email: Optional[str] = None
    is_moderator: bool = False

class WebRTCSignalingMessage(BaseModel):
    type: str  # offer, answer, ice-candidate, chat, user_update, ping
    data: dict
    to: Optional[str] = None
    from_user: Optional[str] = None

class WebRTCChatMessage(BaseModel):
    message: str
    message_type: str = "text"

class WebRTCUserUpdate(BaseModel):
    is_video_on: Optional[bool] = None
    is_audio_on: Optional[bool] = None
    device_info: Optional[dict] = None

class WebRTCStatsResponse(BaseModel):
    active_connections: int
    active_meetings: int
    total_participants: int
    meeting_rooms: dict
    timestamp: datetime

class WebRTCConnectionLogResponse(BaseModel):
    id: int
    meeting_id: str
    user_id: str
    event_type: str
    event_data: Optional[str]
    timestamp: datetime
    ip_address: Optional[str]
    user_agent: Optional[str]

    class Config:
        from_attributes = True

# Video Recording schemas
class VideoRecordingCreate(BaseModel):
    meeting_id: str
    claim_id: Optional[int] = None
    user_id: str
    user_name: str
    video_data: str  # Base64 encoded video data
    video_format: str = "webm"
    duration_seconds: Optional[float] = None
    recording_type: str = "screen"  # screen, camera, both

class VideoRecordingResponse(BaseModel):
    id: int
    meeting_id: str
    claim_id: Optional[int]
    user_id: str
    user_name: str
    video_format: str
    duration_seconds: Optional[float]
    file_size_bytes: Optional[int]
    recording_type: str
    created_at: datetime
    view_url: Optional[str] = None  # URL to view the video
    download_url: Optional[str] = None  # URL to download the video
    file_path: Optional[str] = None  # Path to the saved video file
    filename: Optional[str] = None  # Original filename of the video

    class Config:
        from_attributes = True

# Image Capture schemas
class ImageCaptureCreate(BaseModel):
    meeting_id: str
    claim_id: Optional[int] = None
    user_id: str
    user_name: str
    image_data: str  # Base64 encoded image data
    image_format: str = "png"
    image_type: str = "screenshot"  # screenshot, selfie, etc.

class DualImageCaptureCreate(BaseModel):
    meeting_id: str
    claim_id: Optional[int] = None
    doctor_image_data: str  # Base64 encoded doctor image
    patient_image_data: str  # Base64 encoded patient image
    image_format: str = "png"

class ImageCaptureResponse(BaseModel):
    id: int
    meeting_id: str
    claim_id: Optional[int]
    user_id: str
    user_name: str
    image_format: str
    image_type: str
    file_size_bytes: Optional[int]
    captured_at: datetime
    view_url: Optional[str] = None  # URL to view the image
    download_url: Optional[str] = None  # URL to download the image

    class Config:
        from_attributes = True

class DualImageCaptureResponse(BaseModel):
    doctor_image: ImageCaptureResponse
    patient_image: ImageCaptureResponse

    class Config:
        from_attributes = True

# Location schemas
class LocationCreate(BaseModel):
    claim_id: Optional[int] = None
    room_id: Optional[str] = None
    user_role: str  # doctor, patient
    latitude: float
    longitude: float
    accuracy: Optional[float] = None  # GPS accuracy in meters
    address: Optional[str] = None  # Human-readable address

class LocationResponse(BaseModel):
    id: str
    claim_id: Optional[int]
    room_id: Optional[str]
    patient_latitude: Optional[float]
    patient_longitude: Optional[float]
    patient_address: Optional[str]
    patient_location_timestamp: Optional[datetime]
    patient_location_accuracy: Optional[float]
    doctor_latitude: Optional[float]
    doctor_longitude: Optional[float]
    doctor_address: Optional[str]
    doctor_location_timestamp: Optional[datetime]
    doctor_location_accuracy: Optional[float]
    distance_km: Optional[float]
    status: Optional[str]
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True
