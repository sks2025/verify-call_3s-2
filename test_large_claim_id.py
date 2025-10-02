#!/usr/bin/env python3
"""
Test script to verify that large claim_id values can be stored successfully
"""

import asyncio
import os
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

async def test_large_claim_id():
    """Test inserting a large claim_id value"""
    
    # Get database URL from environment
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        print("❌ Error: DATABASE_URL environment variable is not set")
        return False
    
    print(f"🔍 Testing large claim_id insertion...")
    print(f"📊 Database URL: {database_url}")
    
    # The problematic claim_id from the error
    test_claim_id = 123456654321
    
    try:
        engine = create_async_engine(database_url, echo=False)
        
        async with engine.begin() as conn:
            print(f"\n1. Testing claim_id: {test_claim_id}")
            
            # Test inserting into locations table (the one that was failing)
            print("   Testing locations table...")
            await conn.execute(text("""
                INSERT INTO locations (
                    id, claim_id, "doctorLatitude", "doctorLongitude", 
                    "doctorAddress", "doctorLocationTimestamp", "doctorLocationAccuracy",
                    status, "createdAt", "updatedAt"
                ) VALUES (
                    gen_random_uuid(), :claim_id, 27.17783553966863, 75.71939974979054,
                    'Test Address', NOW(), 55.0, 'active', NOW(), NOW()
                );
            """), {"claim_id": test_claim_id})
            
            print("   ✅ Locations table: Large claim_id inserted successfully!")
            
            # Test inserting into meetingvideos table
            print("   Testing meetingvideos table...")
            await conn.execute(text("""
                INSERT INTO meetingvideos (
                    meeting_id, claim_id, user_id, user_name, 
                    video_data, video_format, recording_type
                ) VALUES (
                    'test_meeting_large_claim', :claim_id, 'test_user', 'Test User',
                    'dGVzdF92aWRlb19kYXRh', 'webm', 'screen'
                );
            """), {"claim_id": test_claim_id})
            
            print("   ✅ MeetingVideos table: Large claim_id inserted successfully!")
            
            # Clean up test records
            print("\n2. Cleaning up test records...")
            await conn.execute(text("DELETE FROM locations WHERE claim_id = :claim_id"), {"claim_id": test_claim_id})
            await conn.execute(text("DELETE FROM meetingvideos WHERE meeting_id = 'test_meeting_large_claim'"))
            print("   ✅ Test records cleaned up")
            
            print(f"\n🎉 SUCCESS! Large claim_id ({test_claim_id}) can now be stored successfully!")
            print("   The 'integer out of range' error has been fixed.")
            return True
            
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        print("   The migration may not have been run yet.")
        print("   Please run: ./run_migration_now.sh")
        return False

if __name__ == "__main__":
    print("🧪 Testing Large Claim ID Support")
    print("=" * 50)
    
    success = asyncio.run(test_large_claim_id())
    
    print("\n" + "=" * 50)
    if success:
        print("✅ All tests passed! The fix is working correctly.")
    else:
        print("❌ Tests failed. Please run the migration first.")
