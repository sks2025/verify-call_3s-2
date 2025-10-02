#!/usr/bin/env python3
"""
Database migration script to add view_url, file_path, and filename columns
to meetingvideos and images tables.
"""

import asyncio
import asyncpg
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def add_view_url_columns():
    """Add view_url, file_path, and filename columns to database tables"""
    
    # Database connection parameters
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/verify_call_db")
    
    # Convert SQLAlchemy URL to asyncpg format
    if DATABASE_URL.startswith("postgresql+asyncpg://"):
        DATABASE_URL = DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://")
    
    try:
        # Connect to database
        conn = await asyncpg.connect(DATABASE_URL)
        print("✅ Connected to database")
        
        # Add columns to meetingvideos table
        print("📝 Adding columns to meetingvideos table...")
        
        await conn.execute("""
            ALTER TABLE meetingvideos 
            ADD COLUMN IF NOT EXISTS view_url TEXT,
            ADD COLUMN IF NOT EXISTS file_path TEXT,
            ADD COLUMN IF NOT EXISTS filename VARCHAR(255);
        """)
        print("✅ Added columns to meetingvideos table")
        
        # Add columns to images table
        print("📝 Adding columns to images table...")
        
        await conn.execute("""
            ALTER TABLE images 
            ADD COLUMN IF NOT EXISTS view_url TEXT,
            ADD COLUMN IF NOT EXISTS file_path TEXT,
            ADD COLUMN IF NOT EXISTS filename VARCHAR(255);
        """)
        print("✅ Added columns to images table")
        
        # Verify the columns were added
        print("🔍 Verifying columns were added...")
        
        # Check meetingvideos table
        meetingvideos_columns = await conn.fetch("""
            SELECT column_name, data_type, is_nullable 
            FROM information_schema.columns 
            WHERE table_name = 'meetingvideos' 
            AND column_name IN ('view_url', 'file_path', 'filename')
            ORDER BY column_name;
        """)
        
        print("📊 meetingvideos table columns:")
        for col in meetingvideos_columns:
            print(f"   - {col['column_name']}: {col['data_type']} (nullable: {col['is_nullable']})")
        
        # Check images table
        images_columns = await conn.fetch("""
            SELECT column_name, data_type, is_nullable 
            FROM information_schema.columns 
            WHERE table_name = 'images' 
            AND column_name IN ('view_url', 'file_path', 'filename')
            ORDER BY column_name;
        """)
        
        print("📊 images table columns:")
        for col in images_columns:
            print(f"   - {col['column_name']}: {col['data_type']} (nullable: {col['is_nullable']})")
        
        print("✅ Database migration completed successfully!")
        
    except Exception as e:
        print(f"❌ Error during migration: {e}")
        raise
    finally:
        if 'conn' in locals():
            await conn.close()
            print("🔌 Database connection closed")

if __name__ == "__main__":
    print("🚀 Starting database migration: Add view_url columns")
    print("=" * 60)
    
    asyncio.run(add_view_url_columns())
    
    print("=" * 60)
    print("🎉 Migration completed!")
