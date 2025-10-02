#!/usr/bin/env python3
"""
Database migration script to add claim_id columns to images and recordings tables
"""

import asyncio
import asyncpg
import os
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine
from app.core.config import settings

async def add_claim_id_columns():
    """Add claim_id columns to images and recordings tables"""
    
    # Database connection string
    database_url = settings.DATABASE_URL
    
    print("🔄 Starting database migration to add claim_id columns...")
    print(f"📊 Database URL: {database_url}")
    
    try:
        # Create async engine
        engine = create_async_engine(database_url, echo=True)
        
        async with engine.begin() as conn:
            print("\n1. Adding claim_id column to images table...")
            
            # Add claim_id column to images table
            await conn.execute(text("""
                ALTER TABLE images 
                ADD COLUMN IF NOT EXISTS claim_id BIGINT 
                REFERENCES claims(id) ON DELETE SET NULL;
            """))
            
            print("✅ Added claim_id column to images table")
            
            print("\n2. Adding claim_id column to recordings table...")
            
            # Add claim_id column to recordings table
            await conn.execute(text("""
                ALTER TABLE recordings 
                ADD COLUMN IF NOT EXISTS claim_id BIGINT 
                REFERENCES claims(id) ON DELETE SET NULL;
            """))
            
            print("✅ Added claim_id column to recordings table")
            
            print("\n3. Creating indexes for better performance...")
            
            # Create indexes for claim_id columns
            await conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_images_claim_id 
                ON images(claim_id);
            """))
            
            await conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_recordings_claim_id 
                ON recordings(claim_id);
            """))
            
            print("✅ Created indexes for claim_id columns")
            
            print("\n4. Verifying table structure...")
            
            # Check images table structure
            result = await conn.execute(text("""
                SELECT column_name, data_type, is_nullable 
                FROM information_schema.columns 
                WHERE table_name = 'images' 
                AND column_name = 'claim_id';
            """))
            
            images_claim_id = result.fetchone()
            if images_claim_id:
                print(f"✅ Images table: claim_id column exists - {images_claim_id}")
            else:
                print("❌ Images table: claim_id column not found")
            
            # Check recordings table structure
            result = await conn.execute(text("""
                SELECT column_name, data_type, is_nullable 
                FROM information_schema.columns 
                WHERE table_name = 'recordings' 
                AND column_name = 'claim_id';
            """))
            
            recordings_claim_id = result.fetchone()
            if recordings_claim_id:
                print(f"✅ Recordings table: claim_id column exists - {recordings_claim_id}")
            else:
                print("❌ Recordings table: claim_id column not found")
        
        print("\n🎉 Database migration completed successfully!")
        print("📋 Summary:")
        print("   - Added claim_id column to images table")
        print("   - Added claim_id column to recordings table")
        print("   - Created indexes for better performance")
        print("   - Added foreign key constraints to claims table")
        
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        print("🔧 Please check your database connection and try again.")
        raise

async def verify_migration():
    """Verify that the migration was successful"""
    
    print("\n🔍 Verifying migration...")
    
    try:
        engine = create_async_engine(settings.DATABASE_URL, echo=False)
        
        async with engine.begin() as conn:
            # Check if we can insert a test record with claim_id
            print("Testing insert with claim_id...")
            
            # First, let's check if there are any claims in the database
            result = await conn.execute(text("SELECT id FROM claims LIMIT 1;"))
            claim = result.fetchone()
            
            if claim:
                test_claim_id = claim[0]
                print(f"Found test claim ID: {test_claim_id}")
                
                # Test insert into images table
                await conn.execute(text("""
                    INSERT INTO images (
                        meeting_id, claim_id, user_id, user_name, 
                        image_data, image_format, image_type, file_size_bytes
                    ) VALUES (
                        'test_migration', :claim_id, 'test_user', 'Test User',
                        'test_data', 'png', 'test', 100
                    );
                """), {"claim_id": test_claim_id})
                
                print("✅ Test insert to images table successful")
                
                # Clean up test record
                await conn.execute(text("DELETE FROM images WHERE meeting_id = 'test_migration';"))
                print("✅ Test record cleaned up")
                
            else:
                print("⚠️ No claims found in database - skipping insert test")
            
            print("✅ Migration verification completed successfully!")
            
    except Exception as e:
        print(f"❌ Migration verification failed: {e}")
        raise

if __name__ == "__main__":
    print("🚀 Database Migration: Adding claim_id columns")
    print("=" * 50)
    
    # Run the migration
    asyncio.run(add_claim_id_columns())
    
    # Verify the migration
    asyncio.run(verify_migration())
    
    print("\n" + "=" * 50)
    print("🎉 All done! The claim_id columns have been added successfully.")
    print("💡 You can now use the API with claim_id parameters.")
