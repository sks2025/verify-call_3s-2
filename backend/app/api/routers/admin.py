from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional
import os

from app.db.session import get_session
from app.db.models import User
from app.db.schemas import AdminCreate, AdminLogin, AdminResponse, AdminAuthResponse

# Password hashing
pwd_context = CryptContext(
    schemes=["bcrypt"], 
    deprecated="auto",
    bcrypt__rounds=12
)

# JWT settings
SECRET_KEY = os.getenv("JWT_SECRET", "your-super-secret-jwt-key-change-this")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# Admin signup code (in production, this should be stored securely)
ADMIN_SIGNUP_CODE = os.getenv("ADMIN_SIGNUP_CODE", "admin123")

router = APIRouter(prefix="/admin", tags=["admin"])

# Utility functions
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "role": "admin"})  # Add role to token
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_admin(request: Request, session: AsyncSession = Depends(get_session)):
    """Get current admin user from JWT token"""
    # Get token from Authorization header
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )
    
    token = auth_header.split(" ")[1]
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        user_role: str = payload.get("role")
        
        if user_id is None or user_role != "admin":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )
    
    # Get user from database and verify admin role
    result = await session.execute(
        select(User).where(User.id == int(user_id), User.role == "admin", User.is_active == True)
    )
    admin_user = result.scalar_one_or_none()
    
    if admin_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin user not found or inactive"
        )
    
    return admin_user

@router.post("/signup", response_model=AdminAuthResponse)
async def admin_signup(admin: AdminCreate, response: Response, session: AsyncSession = Depends(get_session)):
    """Admin signup endpoint - requires special admin code"""
    
    # Verify admin signup code
    if admin.admin_code != ADMIN_SIGNUP_CODE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid admin signup code"
        )
    
    # Check if user already exists
    result = await session.execute(select(User).where(User.email == admin.email))
    existing_user = result.scalar_one_or_none()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
    
    # Validate password
    if len(admin.password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters long"
        )
    
    # Create new admin user
    hashed_password = get_password_hash(admin.password)
    stmt = insert(User).values(
        email=admin.email,
        password=hashed_password,
        role="admin",
        is_active=True
    ).returning(User.id, User.email, User.role, User.is_active)
    
    result = await session.execute(stmt)
    new_admin = result.fetchone()
    await session.commit()
    
    # Generate token
    access_token = create_access_token(data={"sub": str(new_admin.id)})
    
    # Set cookie (for automatic browser handling)
    response.set_cookie(
        key="adminAccessToken",
        value=access_token,
        httponly=True,
        secure=False,  # Set to True in production
        samesite="strict",
        max_age=3600  # 1 hour
    )
    
    return {
        "message": "Admin created successfully",
        "admin": {
            "id": new_admin.id, 
            "email": new_admin.email,
            "role": new_admin.role,
            "is_active": new_admin.is_active
        },
        "access_token": access_token
    }

@router.post("/login", response_model=AdminAuthResponse)
async def admin_login(admin: AdminLogin, response: Response, session: AsyncSession = Depends(get_session)):
    """Admin login endpoint"""
    
    # Find admin user
    result = await session.execute(
        select(User).where(User.email == admin.email, User.role == "admin")
    )
    db_admin = result.scalar_one_or_none()
    
    if not db_admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Check if admin is active
    if not db_admin.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin account is deactivated"
        )
    
    # Verify password
    if not verify_password(admin.password, db_admin.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Generate token
    access_token = create_access_token(data={"sub": str(db_admin.id)})
    
    # Set cookie (for automatic browser handling)
    response.set_cookie(
        key="adminAccessToken",
        value=access_token,
        httponly=True,
        secure=False,  # Set to True in production
        samesite="strict",
        max_age=3600  # 1 hour
    )
    
    return {
        "message": "Admin login successful",
        "admin": {
            "id": db_admin.id, 
            "email": db_admin.email,
            "role": db_admin.role,
            "is_active": db_admin.is_active
        },
        "access_token": access_token
    }

@router.post("/logout")
async def admin_logout(response: Response):
    """Admin logout endpoint"""
    response.delete_cookie("adminAccessToken")
    return {"message": "Admin logged out successfully"}

@router.get("/me", response_model=AdminResponse)
async def get_admin_profile(current_admin: User = Depends(get_current_admin)):
    """Get current admin profile"""
    return {
        "id": current_admin.id,
        "email": current_admin.email,
        "role": current_admin.role,
        "is_active": current_admin.is_active
    }

@router.get("/dashboard")
async def admin_dashboard(current_admin: User = Depends(get_current_admin)):
    """Admin dashboard endpoint - example of protected admin route"""
    return {
        "message": f"Welcome to admin dashboard, {current_admin.email}",
        "admin_id": current_admin.id,
        "permissions": ["view_all_claims", "manage_users", "system_settings"]
    }
