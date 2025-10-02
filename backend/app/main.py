from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.core.config import settings
from app.db.session import engine
from app.db.models import Base
from app.api.routers import forms, meetings, recordings, claims, jaas, s3, admin, webrtc, pdf
from app.auth import router as auth_router
import os

app = FastAPI(title=settings.PROJECT_NAME, redirect_slashes=False)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix=settings.API_PREFIX)
app.include_router(admin.router, prefix=settings.API_PREFIX)
app.include_router(forms.router, prefix=settings.API_PREFIX)
app.include_router(meetings.router, prefix=settings.API_PREFIX)
app.include_router(recordings.router, prefix=settings.API_PREFIX)
app.include_router(claims.router, prefix=settings.API_PREFIX)
app.include_router(jaas.router, prefix=settings.API_PREFIX)
app.include_router(s3.router, prefix=settings.API_PREFIX)
app.include_router(webrtc.router, prefix=settings.API_PREFIX)
app.include_router(pdf.router, prefix=settings.API_PREFIX)

# Mount static files for uploads directory
uploads_dir = "uploads"
backend_uploads_dir = "backend/uploads"

# Try backend/uploads first (where files are actually saved)
if os.path.exists(backend_uploads_dir):
    app.mount("/uploads", StaticFiles(directory=backend_uploads_dir), name="uploads")
    print(f"✅ Static files mounted at /uploads from directory: {os.path.abspath(backend_uploads_dir)}")
elif os.path.exists(uploads_dir):
    app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")
    print(f"✅ Static files mounted at /uploads from directory: {os.path.abspath(uploads_dir)}")
else:
    print(f"⚠️ Uploads directory not found: {os.path.abspath(uploads_dir)} or {os.path.abspath(backend_uploads_dir)}")

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)