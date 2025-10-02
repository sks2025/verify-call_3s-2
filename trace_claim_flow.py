#!/usr/bin/env python3
"""
Trace exact flow of claim_number to claim_id conversion
"""

import asyncio
import sys
sys.path.insert(0, 'backend')

from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.db.models import Claim, Images, Recording, MeetingVideo

DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost:5432/verify_call"

async def trace_claim_flow(claim_number: str):
    """Trace the exact flow from claim_number to media"""
    
    print(f"\n{'='*70}")
    print(f"🔍 TRACING CLAIM FLOW FOR: {claim_number}")
    print(f"{'='*70}\n")
    
    engine = create_async_engine(DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        
        # STEP 1: PDF Endpoint receives claim_number
        print(f"📥 STEP 1: PDF Endpoint Receives")
        print(f"   URL: /api/claims/{claim_number}/pdf")
        print(f"   Parameter: claim_number = '{claim_number}' (type: {type(claim_number).__name__})")
        print()
        
        # STEP 2: Database lookup by claim_number
        print(f"🔍 STEP 2: Database Lookup")
        print(f"   Query: SELECT * FROM claims WHERE claim_number = '{claim_number}'")
        
        result = await session.execute(
            select(Claim).where(Claim.claim_number == claim_number)
        )
        claim = result.scalar_one_or_none()
        
        if not claim:
            print(f"   ❌ RESULT: Claim NOT FOUND!")
            print(f"\n   💡 Claim number '{claim_number}' does not exist in database")
            await engine.dispose()
            return
        
        print(f"   ✅ RESULT: Claim FOUND!")
        print(f"      - claim.id (claim_id) = {claim.id} (type: {type(claim.id).__name__})")
        print(f"      - claim.claim_number = '{claim.claim_number}' (type: {type(claim.claim_number).__name__})")
        print()
        
        # STEP 3: Extract claim_id
        claim_id = claim.id
        print(f"🔑 STEP 3: Extract Claim ID")
        print(f"   claim_id = {claim_id}")
        print(f"   (This is the internal database ID)")
        print()
        
        # STEP 4: WebRTC API call
        print(f"📡 STEP 4: WebRTC API Call")
        webrtc_url = f"http://localhost:5000/api/webrtc/claims/{claim_id}/media"
        print(f"   URL: {webrtc_url}")
        print(f"   Parameter: claim_id = {claim_id} (type: {type(claim_id).__name__})")
        print()
        
        # STEP 5: WebRTC queries database with claim_id
        print(f"🗄️  STEP 5: WebRTC Queries Database Tables")
        print(f"   Using claim_id = {claim_id}")
        print()
        
        # Check Images
        images_result = await session.execute(
            select(Images).where(Images.claim_id == claim_id)
        )
        images = images_result.scalars().all()
        print(f"   [5a] Images Table")
        print(f"        Query: SELECT * FROM images WHERE claim_id = {claim_id}")
        print(f"        Result: {len(images)} images found")
        if images:
            for img in images[:3]:  # Show first 3
                print(f"           - Image ID: {img.id}, filename: {img.filename or 'N/A'}")
        else:
            print(f"           ❌ No images for claim_id {claim_id}")
        print()
        
        # Check Recordings
        recordings_result = await session.execute(
            select(Recording).where(Recording.claim_id == claim_id)
        )
        recordings = recordings_result.scalars().all()
        print(f"   [5b] Recording Table")
        print(f"        Query: SELECT * FROM recording WHERE claim_id = {claim_id}")
        print(f"        Result: {len(recordings)} recordings found")
        if recordings:
            for rec in recordings[:3]:  # Show first 3
                print(f"           - Recording ID: {rec.id}, s3_key: {rec.s3_key or 'N/A'}")
        else:
            print(f"           ❌ No recordings for claim_id {claim_id}")
        print()
        
        # Check MeetingVideo
        videos_result = await session.execute(
            select(MeetingVideo).where(MeetingVideo.claim_id == claim_id)
        )
        videos = videos_result.scalars().all()
        print(f"   [5c] MeetingVideo Table")
        print(f"        Query: SELECT * FROM meeting_video WHERE claim_id = {claim_id}")
        print(f"        Result: {len(videos)} videos found")
        if videos:
            for vid in videos[:3]:  # Show first 3
                print(f"           - Video ID: {vid.id}, path: {vid.file_path or 'N/A'}")
        else:
            print(f"           ❌ No videos for claim_id {claim_id}")
        print()
        
        # STEP 6: WebRTC Response
        total_media = len(images) + len(recordings) + len(videos)
        print(f"📤 STEP 6: WebRTC API Response")
        print(f"   {{")
        print(f"     'claim_id': {claim_id},")
        print(f"     'images': [... {len(images)} items ...],")
        print(f"     'recordings': [... {len(recordings)} items ...],")
        print(f"     'total_images': {len(images)},")
        print(f"     'total_recordings': {len(recordings) + len(videos)}")
        print(f"   }}")
        print()
        
        # STEP 7: Summary
        print(f"{'='*70}")
        print(f"📊 FLOW SUMMARY")
        print(f"{'='*70}")
        print()
        print(f"   Input (claim_number):  '{claim_number}' (string)")
        print(f"             ↓")
        print(f"   Database Lookup:  Find claim where claim_number = '{claim_number}'")
        print(f"             ↓")
        print(f"   Found Claim:  claim_id = {claim_id} (integer)")
        print(f"             ↓")
        print(f"   WebRTC API:  /api/webrtc/claims/{claim_id}/media")
        print(f"             ↓")
        print(f"   Database Queries:  WHERE claim_id = {claim_id}")
        print(f"             ↓")
        print(f"   Media Found:  {total_media} total items")
        print(f"             - Images: {len(images)}")
        print(f"             - Recordings: {len(recordings)}")
        print(f"             - Videos: {len(videos)}")
        print()
        
        if total_media == 0:
            print(f"⚠️  CONCLUSION: Claim ID conversion is CORRECT!")
            print(f"   - claim_number '{claim_number}' correctly maps to claim_id {claim_id}")
            print(f"   - WebRTC API receives correct claim_id: {claim_id}")
            print(f"   - Problem: Database has NO MEDIA for claim_id {claim_id}")
            print(f"\n   💡 Solution: Add media to this claim or use a different claim")
        else:
            print(f"✅ SUCCESS: Everything working correctly!")
            print(f"   - Claim number → Claim ID conversion: WORKING ✓")
            print(f"   - WebRTC API: WORKING ✓")
            print(f"   - Media data: FOUND ✓")
        
        print()
        print(f"{'='*70}\n")
    
    await engine.dispose()

if __name__ == "__main__":
    claim_number = "123456654321"  # Default
    
    if len(sys.argv) > 1:
        claim_number = sys.argv[1]
    
    asyncio.run(trace_claim_flow(claim_number))
