#!/usr/bin/env python3
"""
Database migration script to add claim_id column to meetingvideos table
"""

import asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine
from app.core.config import settings

async def add_claim_id_to_meeting_videos():
    """Add claim_id column to meetingvideos table"""
    
    database_url = settings.DATABASE_URL
    
    print("🔄 Adding claim_id column to meetingvideos table...")
    print(f"📊 Database URL: {database_url}")
    
    try:
        engine = create_async_engine(database_url, echo=True)
        
        async with engine.begin() as conn:
            print("\n1. Adding claim_id column to meetingvideos table...")
            
            # Add claim_id column to meetingvideos table
            await conn.execute(text("""
                ALTER TABLE meetingvideos 
                ADD COLUMN IF NOT EXISTS claim_id BIGINT;
            """))
            
            print("✅ Added claim_id column to meetingvideos table")
            
            print("\n2. Creating index for better performance...")
            
            # Create index for claim_id column
            await conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_meetingvideos_claim_id 
                ON meetingvideos(claim_id);
            """))
            
            print("✅ Created index for claim_id column")
            
            print("\n3. Verifying table structure...")
            
            # Check meetingvideos table structure
            result = await conn.execute(text("""
                SELECT column_name, data_type, is_nullable 
                FROM information_schema.columns 
                WHERE table_name = 'meetingvideos' 
                AND column_name = 'claim_id';
            """))
            
            claim_id_column = result.fetchone()
            if claim_id_column:
                print(f"✅ MeetingVideos table: claim_id column exists - {claim_id_column}")
            else:
                print("❌ MeetingVideos table: claim_id column not found")
        
        print("\n🎉 Database migration completed successfully!")
        print("📋 Summary:")
        print("   - Added claim_id column to meetingvideos table")
        print("   - Created index for better performance")
        print("   - Video recordings can now be linked to claims")
        
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        print("🔧 Please check your database connection and try again.")
        raise

async def test_meeting_videos_claim_id():
    """Test that we can now insert video recordings with claim_id"""
    
    print("\n🔍 Testing video recording with claim_id...")
    
    try:
        engine = create_async_engine(settings.DATABASE_URL, echo=False)
        
        async with engine.begin() as conn:
            # Test insert with claim_id
            print("Testing insert with claim_id (123456)...")
            
            await conn.execute(text("""
                INSERT INTO meetingvideos (
                    meeting_id, claim_id, user_id, user_name, 
                    video_data, video_format, recording_type, captured_at
                ) VALUES (
                    'test_meeting', 123456, 'test_user', 'Test User',
                    'dGVzdF92aWRlb19kYXRh', 'webm', 'screen', NOW()
                );
            """))
            
            print("✅ Insert with claim_id succeeded!")
            
            # Clean up test record
            await conn.execute(text("DELETE FROM meetingvideos WHERE meeting_id = 'test_meeting';"))
            print("✅ Test record cleaned up")
            
            print("✅ Video recording claim_id testing completed successfully!")
            
    except Exception as e:
        print(f"❌ Video recording claim_id testing failed: {e}")
        raise

if __name__ == "__main__":
    print("🚀 Database Migration: Adding claim_id to meetingvideos")
    print("=" * 50)
    
    # Run the migration
    asyncio.run(add_claim_id_to_meeting_videos())
    
    # Test the migration
    asyncio.run(test_meeting_videos_claim_id())
    
    print("\n" + "=" * 50)
    print("🎉 All done! The claim_id column has been added to meetingvideos.")
    print("💡 You can now save video recordings with claim_id.")
