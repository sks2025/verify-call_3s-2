#!/usr/bin/env python3
"""
Check if media exists in database for a claim_id
"""

import asyncio
import sys
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# Add backend to path
sys.path.insert(0, 'backend')

from app.db.models import Images, Recording, MeetingVideo, Claim

DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost:5432/verify_call"

async def check_media_for_claim(claim_id: int):
    """Check all media tables for a specific claim_id"""
    
    print(f"\n{'='*60}")
    print(f"Checking Media for Claim ID: {claim_id}")
    print(f"{'='*60}\n")
    
    # Create async engine
    engine = create_async_engine(DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # Check if claim exists
        print("[1] Checking if claim exists...")
        claim_result = await session.execute(select(Claim).where(Claim.id == claim_id))
        claim = claim_result.scalar_one_or_none()
        
        if claim:
            print(f"✅ Claim found: ID={claim.id}, claim_number={claim.claim_number}")
        else:
            print(f"❌ Claim ID {claim_id} NOT FOUND in database!")
            return
        
        print()
        
        # Check Images table
        print("[2] Checking Images table...")
        images_result = await session.execute(select(Images).where(Images.claim_id == claim_id))
        images = images_result.scalars().all()
        
        if images:
            print(f"✅ Found {len(images)} images:")
            for img in images:
                print(f"   - Image ID: {img.id}, filename: {img.filename or 'N/A'}")
        else:
            print(f"❌ No images found for claim_id {claim_id}")
        
        print()
        
        # Check Recording table
        print("[3] Checking Recording table (S3 recordings)...")
        recordings_result = await session.execute(select(Recording).where(Recording.claim_id == claim_id))
        recordings = recordings_result.scalars().all()
        
        if recordings:
            print(f"✅ Found {len(recordings)} recordings:")
            for rec in recordings:
                print(f"   - Recording ID: {rec.id}, s3_key: {rec.s3_key or 'N/A'}")
        else:
            print(f"❌ No recordings found in Recording table for claim_id {claim_id}")
        
        print()
        
        # Check MeetingVideo table
        print("[4] Checking MeetingVideo table (local recordings)...")
        videos_result = await session.execute(select(MeetingVideo).where(MeetingVideo.claim_id == claim_id))
        videos = videos_result.scalars().all()
        
        if videos:
            print(f"✅ Found {len(videos)} meeting videos:")
            for vid in videos:
                print(f"   - Video ID: {vid.id}, file_path: {vid.file_path or 'N/A'}")
        else:
            print(f"❌ No videos found in MeetingVideo table for claim_id {claim_id}")
        
        print()
        
        # Summary
        print(f"{'='*60}")
        print("Summary:")
        print(f"  Images: {len(images)}")
        print(f"  Recordings (S3): {len(recordings)}")
        print(f"  Meeting Videos: {len(videos)}")
        print(f"  Total Media: {len(images) + len(recordings) + len(videos)}")
        print(f"{'='*60}\n")
        
        if len(images) + len(recordings) + len(videos) == 0:
            print("⚠️  NO MEDIA FOUND!")
            print("   Possible reasons:")
            print("   1. No video call was made for this claim")
            print("   2. No images were captured during the call")
            print("   3. No recordings were saved")
            print("   4. Wrong claim_id")
            print()
            print("💡 To add media, make a video call and capture images/recordings")
    
    await engine.dispose()

async def list_all_claims_with_media():
    """List all claims that have media"""
    
    print(f"\n{'='*60}")
    print("Claims with Media in Database")
    print(f"{'='*60}\n")
    
    engine = create_async_engine(DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # Get all claims
        claims_result = await session.execute(select(Claim))
        claims = claims_result.scalars().all()
        
        print(f"Total Claims: {len(claims)}\n")
        
        for claim in claims:
            # Count media for each claim
            images_result = await session.execute(select(Images).where(Images.claim_id == claim.id))
            images_count = len(images_result.scalars().all())
            
            recordings_result = await session.execute(select(Recording).where(Recording.claim_id == claim.id))
            recordings_count = len(recordings_result.scalars().all())
            
            videos_result = await session.execute(select(MeetingVideo).where(MeetingVideo.claim_id == claim.id))
            videos_count = len(videos_result.scalars().all())
            
            total_media = images_count + recordings_count + videos_count
            
            if total_media > 0:
                print(f"✅ Claim ID: {claim.id}, Number: {claim.claim_number}")
                print(f"   Images: {images_count}, Recordings: {recordings_count}, Videos: {videos_count}")
                print()
    
    await engine.dispose()

if __name__ == "__main__":
    claim_id = 6  # Default
    
    if len(sys.argv) > 1:
        claim_id = int(sys.argv[1])
    
    print("\n🔍 Media Database Checker")
    
    # Check specific claim
    asyncio.run(check_media_for_claim(claim_id))
    
    # List all claims with media
    print("\n" + "="*60)
    choice = input("Want to see all claims with media? (y/n): ")
    if choice.lower() == 'y':
        asyncio.run(list_all_claims_with_media())
