# Backend WebRTC Implementation

## Overview

This document describes the complete WebRTC backend implementation with WebSocket signaling server, database persistence, and REST API endpoints.

## Architecture

### Components

1. **WebSocket Signaling Server** - Real-time communication for WebRTC peer connections
2. **Database Models** - Persistent storage for meetings, participants, and chat messages
3. **REST API** - HTTP endpoints for meeting management
4. **Redis Cache** - Temporary storage for active meeting data
5. **Service Layer** - Business logic for WebRTC operations

### Technology Stack

- **FastAPI** - Web framework with automatic API documentation
- **WebSockets** - Real-time bidirectional communication
- **PostgreSQL** - Primary database for persistent storage
- **Redis** - Caching and temporary data storage
- **SQLAlchemy** - ORM for database operations
- **Pydantic** - Data validation and serialization

## Database Schema

### WebRTC Tables

#### `webrtc_meetings`
- `id` - Primary key
- `meeting_id` - Unique meeting identifier (8 characters)
- `meeting_name` - Human-readable meeting name
- `created_by` - User who created the meeting
- `created_by_email` - Email of meeting creator
- `is_private` - Whether meeting is private
- `status` - Meeting status (active, ended, expired)
- `started_at` - Meeting start timestamp
- `ended_at` - Meeting end timestamp
- `max_participants` - Maximum allowed participants
- `duration_minutes` - Meeting duration

#### `webrtc_participants`
- `id` - Primary key
- `meeting_id` - Foreign key to webrtc_meetings
- `user_id` - Unique user identifier
- `user_name` - Display name
- `user_email` - User email
- `is_moderator` - Whether user is a moderator
- `is_connected` - Current connection status
- `joined_at` - Join timestamp
- `left_at` - Leave timestamp
- `connection_duration` - Total connection time in seconds
- `device_info` - JSON string with device information
- `ip_address` - User's IP address

#### `webrtc_chat_messages`
- `id` - Primary key
- `meeting_id` - Foreign key to webrtc_meetings
- `user_id` - Message sender ID
- `user_name` - Message sender name
- `message` - Message content
- `message_type` - Type of message (text, system, file)
- `created_at` - Message timestamp

#### `webrtc_connection_logs`
- `id` - Primary key
- `meeting_id` - Foreign key to webrtc_meetings
- `user_id` - User ID
- `event_type` - Type of event (connect, disconnect, offer, answer, etc.)
- `event_data` - JSON string with event details
- `timestamp` - Event timestamp
- `ip_address` - User's IP address
- `user_agent` - Browser/client information

## API Endpoints

### Meeting Management

#### Create Meeting
```http
POST /api/webrtc/meetings/create
Content-Type: application/json

{
  "meeting_name": "My Meeting",
  "user_name": "John Doe",
  "user_email": "john@example.com",
  "is_private": false,
  "max_participants": 10
}
```

**Response:**
```json
{
  "id": 1,
  "meeting_id": "abc12345",
  "meeting_name": "My Meeting",
  "created_by": "John Doe",
  "created_by_email": "john@example.com",
  "is_private": false,
  "status": "active",
  "started_at": "2024-01-01T10:00:00Z",
  "ended_at": null,
  "max_participants": 10,
  "duration_minutes": null
}
```

#### Get Meeting Info
```http
GET /api/webrtc/meetings/{meeting_id}/info
```

#### Get Meeting Participants
```http
GET /api/webrtc/meetings/{meeting_id}/participants
```

#### End Meeting
```http
DELETE /api/webrtc/meetings/{meeting_id}?ended_by=user_id
```

### Chat Messages

#### Get Chat Messages
```http
GET /api/webrtc/meetings/{meeting_id}/chat?limit=50
```

### Statistics

#### Get Meeting Stats
```http
GET /api/webrtc/meetings/{meeting_id}/stats
```

#### Get Service Stats
```http
GET /api/webrtc/stats
```

#### Health Check
```http
GET /api/webrtc/health
```

### User Meetings

#### Get User's Meetings
```http
GET /api/webrtc/users/{user_email}/meetings?limit=10
```

## WebSocket Signaling

### Connection
```javascript
const ws = new WebSocket('ws://localhost:5000/api/webrtc/ws/{meeting_id}/{user_id}');
```

### Message Types

#### 1. Offer (WebRTC)
```json
{
  "type": "offer",
  "data": {
    "type": "offer",
    "sdp": "v=0\r\no=- 123456789 2 IN IP4 127.0.0.1\r\n..."
  },
  "to": "target_user_id"
}
```

#### 2. Answer (WebRTC)
```json
{
  "type": "answer",
  "data": {
    "type": "answer",
    "sdp": "v=0\r\no=- 987654321 2 IN IP4 127.0.0.1\r\n..."
  },
  "to": "target_user_id"
}
```

#### 3. ICE Candidate
```json
{
  "type": "ice-candidate",
  "data": {
    "candidate": "candidate:1 1 UDP 2113667326 192.168.1.100 54400 typ host",
    "sdpMLineIndex": 0,
    "sdpMid": "0"
  },
  "to": "target_user_id"
}
```

#### 4. Chat Message
```json
{
  "type": "chat",
  "data": {
    "message": "Hello everyone!",
    "message_type": "text"
  }
}
```

#### 5. User Update
```json
{
  "type": "user_update",
  "data": {
    "is_video_on": true,
    "is_audio_on": false,
    "device_info": {
      "browser": "Chrome",
      "os": "Windows"
    }
  }
}
```

#### 6. Ping/Pong
```json
{
  "type": "ping",
  "data": {}
}
```

### Server Messages

#### Meeting Info
```json
{
  "type": "meeting_info",
  "data": {
    "meeting_id": "abc12345",
    "participants": [
      {
        "user_id": "user1",
        "user_name": "John Doe",
        "is_connected": true,
        "is_video_on": true,
        "is_audio_on": true
      }
    ]
  }
}
```

#### User Joined
```json
{
  "type": "user_joined",
  "data": {
    "user_id": "user2",
    "user_info": {
      "user_name": "Jane Doe",
      "joined_at": "2024-01-01T10:05:00Z"
    }
  }
}
```

#### User Left
```json
{
  "type": "user_left",
  "data": {
    "user_id": "user2"
  }
}
```

#### Chat Message
```json
{
  "type": "chat",
  "data": {
    "id": 123,
    "from": "user1",
    "from_name": "John Doe",
    "message": "Hello everyone!",
    "message_type": "text",
    "timestamp": "2024-01-01T10:05:30Z"
  }
}
```

#### Meeting Ended
```json
{
  "type": "meeting_ended",
  "data": {
    "meeting_id": "abc12345",
    "message": "Meeting has been ended by the host"
  }
}
```

## Setup Instructions

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Database Setup
```bash
# Create WebRTC tables
python create_webrtc_tables.py create

# Or recreate tables
python create_webrtc_tables.py recreate
```

### 3. Redis Setup
```bash
# Install Redis (Ubuntu/Debian)
sudo apt-get install redis-server

# Start Redis
sudo systemctl start redis-server

# Or use Docker
docker run -d -p 6379:6379 redis:alpine
```

### 4. Environment Variables
Create `.env` file:
```env
# Database
DATABASE_URL=postgresql://user:password@localhost/dbname

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379

# Server
HOST=0.0.0.0
PORT=5000
RELOAD=true
```

### 5. Start Server
```bash
# Development
python start_webrtc_server.py

# Or using uvicorn directly
uvicorn app.main:app --host 0.0.0.0 --port 5000 --reload
```

## Usage Examples

### Frontend Integration

#### 1. Create Meeting
```javascript
const createMeeting = async () => {
  const response = await fetch('/api/webrtc/meetings/create', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      meeting_name: 'My Video Call',
      user_name: 'John Doe',
      user_email: 'john@example.com',
      is_private: false,
      max_participants: 10
    })
  });
  
  const meeting = await response.json();
  return meeting.meeting_id;
};
```

#### 2. Connect to WebSocket
```javascript
const connectToMeeting = (meetingId, userId) => {
  const ws = new WebSocket(`ws://localhost:5000/api/webrtc/ws/${meetingId}/${userId}`);
  
  ws.onopen = () => {
    console.log('Connected to meeting');
  };
  
  ws.onmessage = (event) => {
    const message = JSON.parse(event.data);
    handleSignalingMessage(message);
  };
  
  ws.onclose = () => {
    console.log('Disconnected from meeting');
  };
  
  return ws;
};
```

#### 3. Send WebRTC Offer
```javascript
const sendOffer = (ws, offer, targetUserId) => {
  ws.send(JSON.stringify({
    type: 'offer',
    data: offer,
    to: targetUserId
  }));
};
```

#### 4. Send Chat Message
```javascript
const sendChatMessage = (ws, message) => {
  ws.send(JSON.stringify({
    type: 'chat',
    data: {
      message: message,
      message_type: 'text'
    }
  }));
};
```

## Monitoring and Logging

### Health Check
```bash
curl http://localhost:5000/api/webrtc/health
```

### Service Statistics
```bash
curl http://localhost:5000/api/webrtc/stats
```

### Logs
The server logs all WebRTC events including:
- User connections/disconnections
- WebRTC signaling messages
- Chat messages
- Meeting creation/ending
- Errors and exceptions

## Security Considerations

### 1. Authentication
- Implement JWT token validation for API endpoints
- Add user authentication for WebSocket connections
- Validate meeting access permissions

### 2. Rate Limiting
- Implement rate limiting for API endpoints
- Limit WebSocket message frequency
- Prevent spam in chat messages

### 3. Input Validation
- Validate all incoming WebSocket messages
- Sanitize chat message content
- Validate meeting IDs and user IDs

### 4. CORS Configuration
- Configure CORS properly for production
- Restrict WebSocket origins
- Use HTTPS in production

## Performance Optimization

### 1. Database
- Add indexes on frequently queried columns
- Implement connection pooling
- Use database migrations for schema changes

### 2. Redis
- Configure Redis persistence
- Implement Redis clustering for high availability
- Monitor Redis memory usage

### 3. WebSocket
- Implement connection pooling
- Add heartbeat/ping-pong mechanism
- Handle connection timeouts gracefully

## Troubleshooting

### Common Issues

#### 1. WebSocket Connection Failed
- Check CORS configuration
- Verify WebSocket URL format
- Check firewall settings

#### 2. Database Connection Error
- Verify database credentials
- Check database server status
- Ensure tables exist

#### 3. Redis Connection Error
- Check Redis server status
- Verify Redis configuration
- Check network connectivity

#### 4. WebRTC Connection Issues
- Verify STUN server configuration
- Check browser WebRTC support
- Test with different browsers

### Debug Mode
Enable debug logging by setting:
```python
logging.basicConfig(level=logging.DEBUG)
```

## Production Deployment

### 1. Docker
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["python", "start_webrtc_server.py"]
```

### 2. Nginx Configuration
```nginx
upstream webrtc_backend {
    server localhost:5000;
}

server {
    listen 80;
    server_name your-domain.com;

    location /api/ {
        proxy_pass http://webrtc_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /ws/ {
        proxy_pass http://webrtc_backend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 3. Environment Variables
```env
# Production settings
DATABASE_URL=postgresql://user:password@db-host:5432/production_db
REDIS_HOST=redis-host
REDIS_PORT=6379
HOST=0.0.0.0
PORT=5000
RELOAD=false
LOG_LEVEL=info
```

## API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:5000/docs
- **ReDoc**: http://localhost:5000/redoc

The API documentation includes:
- All endpoint descriptions
- Request/response schemas
- Example requests
- Authentication requirements
- Error codes and messages

## Testing

### Unit Tests
```bash
# Run tests
pytest tests/

# Run with coverage
pytest --cov=app tests/
```

### Integration Tests
```bash
# Test WebSocket connections
python tests/test_websocket.py

# Test API endpoints
python tests/test_api.py
```

### Load Testing
```bash
# Test WebSocket performance
python tests/load_test_websocket.py

# Test API performance
python tests/load_test_api.py
```

This backend implementation provides a complete WebRTC signaling solution with persistent storage, real-time communication, and comprehensive API endpoints for building modern video calling applications.
