from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
import uvicorn
import os
from datetime import datetime, timezone
from dotenv import load_dotenv

# Import app modules
from app.core.config import settings
from app.db.session import get_session, engine
from app.db.models import Base
from app.api.routers import forms, meetings, recordings, claims, s3, webrtc, pdf, admin

# Import authentication modules
from app.auth import router as auth_router

# Load environment variables
load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="VerifyCall API",
    description="FastAPI backend for VerifyCall video verification application",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Add CORS headers to all responses
@app.middleware("http")
async def add_cors_headers(request, call_next):
    response = await call_next(request)
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "*"
    return response

# Include routers
app.include_router(auth_router, prefix="/api")
app.include_router(admin.router, prefix="/api")  # ADD THIS LINE FOR ADMIN ROUTES
app.include_router(claims.router, prefix="/api")
app.include_router(forms.router, prefix="/api")
app.include_router(meetings.router, prefix="/api")
app.include_router(recordings.router, prefix="/api")
app.include_router(s3.router, prefix="/api")
app.include_router(webrtc.router, prefix="/api")
app.include_router(pdf.router, prefix="/api")

# Health check endpoint
@app.get("/api/health")
async def health_check():
    return {
        "status": "OK",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "message": "VerifyCall API is running"
    }

# Root endpoint
@app.get("/")
async def root():
    return {"message": "Welcome to VerifyCall FastAPI Backend"}

# Global exception handler
@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    response = JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error"}
    )
    # Add CORS headers to error responses
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "*"
    return response

# Database initialization
@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", 5000)),
        reload=True
    )
