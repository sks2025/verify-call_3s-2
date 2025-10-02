# Admin Authentication API Documentation

## Overview
This document describes the Admin Authentication APIs that have been created for the verify-call application. The admin system provides secure signup and login functionality with role-based access control.

## Features
- Admin-specific signup with special admin code verification
- Secure admin login with JWT token authentication
- Role-based access control (admin vs user)
- Protected admin endpoints
- Admin profile management
- Admin dashboard access

## API Endpoints

### Base URL
All admin endpoints are prefixed with `/api/v1/admin`

### 1. Admin Signup
**POST** `/admin/signup`

Creates a new admin user account with special admin code verification.

#### Request Body
```json
{
  "email": "admin@example.com",
  "password": "adminpassword123",
  "admin_code": "admin123"
}
```

#### Response (Success - 200)
```json
{
  "message": "Admin created successfully",
  "admin": {
    "id": 1,
    "email": "admin@example.com",
    "role": "admin",
    "is_active": true
  },
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

#### Error Responses
- **400 Bad Request**: User already exists or password validation failed
- **403 Forbidden**: Invalid admin signup code

### 2. Admin Login
**POST** `/admin/login`

Authenticates an admin user and returns a JWT access token.

#### Request Body
```json
{
  "email": "admin@example.com",
  "password": "adminpassword123"
}
```

#### Response (Success - 200)
```json
{
  "message": "Admin login successful",
  "admin": {
    "id": 1,
    "email": "admin@example.com",
    "role": "admin",
    "is_active": true
  },
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

#### Error Responses
- **401 Unauthorized**: Invalid credentials
- **403 Forbidden**: Admin account is deactivated

### 3. Admin Profile
**GET** `/admin/me`

Returns the current admin user's profile information.

#### Headers
```
Authorization: Bearer <access_token>
```

#### Response (Success - 200)
```json
{
  "id": 1,
  "email": "admin@example.com",
  "role": "admin",
  "is_active": true
}
```

### 4. Admin Dashboard
**GET** `/admin/dashboard`

Access the admin dashboard with example permissions.

#### Headers
```
Authorization: Bearer <access_token>
```

#### Response (Success - 200)
```json
{
  "message": "Welcome to admin dashboard, admin@example.com",
  "admin_id": 1,
  "permissions": [
    "view_all_claims",
    "manage_users",
    "system_settings"
  ]
}
```

### 5. Admin Logout
**POST** `/admin/logout`

Logs out the current admin user and clears the authentication cookie.

#### Response (Success - 200)
```json
{
  "message": "Admin logged out successfully"
}
```

## Database Schema Changes

### User Model Updates
The `User` model has been updated with the following new fields:

```python
class User(Base):
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20), default="user")  # "user" or "admin"
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
```

## Configuration

### Environment Variables
- `JWT_SECRET`: Secret key for JWT token signing (default: "your-super-secret-jwt-key-change-this")
- `ADMIN_SIGNUP_CODE`: Special code required for admin signup (default: "admin123")

### Security Considerations
1. **Change Default Values**: Update `JWT_SECRET` and `ADMIN_SIGNUP_CODE` in production
2. **HTTPS**: Enable HTTPS in production for secure cookie transmission
3. **Token Expiration**: JWT tokens expire after 60 minutes by default
4. **Password Requirements**: Minimum 8 characters for admin passwords

## Usage Examples

### 1. Create Admin User
```bash
curl -X POST "http://localhost:5000/api/v1/admin/signup" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "password": "adminpassword123",
    "admin_code": "admin123"
  }'
```

### 2. Login as Admin
```bash
curl -X POST "http://localhost:5000/api/v1/admin/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "password": "adminpassword123"
  }'
```

### 3. Access Admin Dashboard
```bash
curl -X GET "http://localhost:5000/api/v1/admin/dashboard" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Testing

A test script `test_admin_api.py` has been provided to test all admin endpoints. Run it with:

```bash
python test_admin_api.py
```

Make sure your backend server is running on `http://localhost:5000` before running the test.

## Integration with Existing System

The admin authentication system integrates seamlessly with the existing user authentication:

1. **Shared Database**: Both user and admin accounts use the same `User` table with role differentiation
2. **JWT Tokens**: Both systems use the same JWT secret and algorithm
3. **Cookie Management**: Separate cookies for admin (`adminAccessToken`) and user (`accessToken`) sessions
4. **Role-based Access**: The `get_current_admin` dependency ensures only admin users can access admin endpoints

## Next Steps

Consider implementing:
1. Admin user management (list, update, deactivate users)
2. Admin audit logging
3. Admin role permissions (super admin, moderator, etc.)
4. Admin password reset functionality
5. Admin session management
6. Rate limiting for admin endpoints
