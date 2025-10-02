#!/usr/bin/env python3
"""
Debug script to check claim data in database
"""

import asyncio
import sys
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from app.db import models

# Database URL
DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost/verify_call"

async def check_claim_data(claim_number: str):
    """Check what data exists for a claim"""
    
    # Create engine and session
    engine = create_async_engine(DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        print(f"\n{'='*60}")
        print(f"Checking data for Claim: {claim_number}")
        print(f"{'='*60}\n")
        
        # 1. Get claim
        result = await session.execute(
            select(models.Claim).where(models.Claim.claim_number == claim_number)
        )
        claim = result.scalar_one_or_none()
        
        if not claim:
            print(f"❌ Claim '{claim_number}' NOT FOUND!")
            print("\nAvailable claims:")
            all_claims = await session.execute(select(models.Claim))
            for c in all_claims.scalars().all():
                print(f"  - {c.claim_number} (ID: {c.id})")
            return
        
        print(f"✅ Claim found: {claim.claim_number} (ID: {claim.id})")
        claim_id = claim.id
        
        # 2. Check images
        images_result = await session.execute(
            select(models.Images).where(models.Images.claim_id == claim_id)
        )
        images = images_result.scalars().all()
        
        print(f"\n📸 Images: {len(images)} found")
        if images:
            for idx, img in enumerate(images, 1):
                print(f"  {idx}. ID: {img.id}, Type: {img.image_type}, Format: {img.image_format}")
                print(f"     Size: {img.file_size_bytes/1024:.1f} KB" if img.file_size_bytes else "     Size: N/A")
                print(f"     View URL: {img.view_url or 'N/A'}")
        else:
            print("  ⚠️  No images found for this claim")
        
        # 3. Check recordings (S3)
        recordings_result = await session.execute(
            select(models.Recording).where(models.Recording.claim_id == claim_id)
        )
        recordings = recordings_result.scalars().all()
        
        print(f"\n🎥 S3 Recordings: {len(recordings)} found")
        if recordings:
            for idx, rec in enumerate(recordings, 1):
                print(f"  {idx}. ID: {rec.id}, S3 Key: {rec.s3_key}")
                print(f"     Duration: {rec.duration_sec}s" if rec.duration_sec else "     Duration: N/A")
                print(f"     URL: {rec.s3_url or 'N/A'}")
        else:
            print("  ⚠️  No S3 recordings found for this claim")
        
        # 4. Check meeting videos
        meeting_videos_result = await session.execute(
            select(models.MeetingVideo).where(models.MeetingVideo.claim_id == claim_id)
        )
        meeting_videos = meeting_videos_result.scalars().all()
        
        print(f"\n🎬 Meeting Videos: {len(meeting_videos)} found")
        if meeting_videos:
            for idx, vid in enumerate(meeting_videos, 1):
                print(f"  {idx}. ID: {vid.id}, Format: {vid.video_format}")
                print(f"     Duration: {vid.duration_seconds:.0f}s" if vid.duration_seconds else "     Duration: N/A")
                print(f"     Size: {vid.file_size_bytes/(1024*1024):.1f} MB" if vid.file_size_bytes else "     Size: N/A")
                print(f"     View URL: {vid.view_url or 'N/A'}")
        else:
            print("  ⚠️  No meeting videos found for this claim")
        
        # 5. Check location
        location_result = await session.execute(
            select(models.Location)
            .where(models.Location.claim_id == claim_id)
            .order_by(models.Location.created_at.desc())
            .limit(1)
        )
        location = location_result.scalar_one_or_none()
        
        print(f"\n📍 Location: {'Found' if location else 'Not Found'}")
        if location:
            if location.doctor_latitude:
                print(f"  Doctor: ({location.doctor_latitude}, {location.doctor_longitude})")
            if location.patient_latitude:
                print(f"  Patient: ({location.patient_latitude}, {location.patient_longitude})")
            if location.distance_km:
                print(f"  Distance: {location.distance_km} km")
        
        # 6. Check meetings
        meetings_result = await session.execute(
            select(models.Meeting).where(models.Meeting.claim_id == claim_id)
        )
        meetings = meetings_result.scalars().all()
        
        print(f"\n🤝 Meetings: {len(meetings)} found")
        if meetings:
            for idx, meeting in enumerate(meetings, 1):
                print(f"  {idx}. Room: {meeting.room_name}, Session: {meeting.session_id}")
        
        # Summary
        total_media = len(images) + len(recordings) + len(meeting_videos)
        print(f"\n{'='*60}")
        print(f"Summary:")
        print(f"  Total Images: {len(images)}")
        print(f"  Total S3 Recordings: {len(recordings)}")
        print(f"  Total Meeting Videos: {len(meeting_videos)}")
        print(f"  Total Media: {total_media}")
        print(f"  Has Location: {'Yes' if location else 'No'}")
        print(f"  Total Meetings: {len(meetings)}")
        print(f"{'='*60}\n")
        
        if total_media == 0:
            print("⚠️  WARNING: No media found for this claim!")
            print("   PDF will not show images or recordings section.\n")
            print("Possible solutions:")
            print("  1. Check if media is uploaded for this claim")
            print("  2. Verify claim_id is correct in images/recordings tables")
            print("  3. Use WebRTC endpoints to upload media first")
        
    await engine.dispose()

if __name__ == "__main__":
    claim_number = sys.argv[1] if len(sys.argv) > 1 else "CLAIM001"
    asyncio.run(check_claim_data(claim_number))
