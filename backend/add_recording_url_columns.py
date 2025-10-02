#!/usr/bin/env python3
"""
Database migration script to add URL columns to recordings table
"""

import asyncio
import asyncpg
import os
from dotenv import load_dotenv

load_dotenv()

async def add_recording_url_columns():
    """Add view_url, file_path, filename, and file_size_bytes columns to recordings table"""
    
    # Database connection parameters
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/verify_call_db")
    
    # Convert SQLAlchemy URL to asyncpg format
    if DATABASE_URL.startswith("postgresql+asyncpg://"):
        DATABASE_URL = DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://")
    
    try:
        # Connect to database
        conn = await asyncpg.connect(DATABASE_URL)
        print("✅ Connected to database")

        # Add columns to recordings table
        await conn.execute("""
            ALTER TABLE recordings
            ADD COLUMN IF NOT EXISTS view_url TEXT,
            ADD COLUMN IF NOT EXISTS file_path TEXT,
            ADD COLUMN IF NOT EXISTS filename VARCHAR(255),
            ADD COLUMN IF NOT EXISTS file_size_bytes INTEGER;
        """)
        print("📝 Adding URL columns to recordings table...")
        print("✅ Added URL columns to recordings table")

        # Verify columns were added
        print("🔍 Verifying columns were added...")
        
        # Check recordings table
        recordings_cols = await conn.fetch("""
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_name = 'recordings' AND column_name IN ('view_url', 'file_path', 'filename', 'file_size_bytes');
        """)
        print("📊 recordings table new columns:")
        for col in recordings_cols:
            print(f"   - {col['column_name']}: {col['data_type']} (nullable: {'YES' if col['is_nullable'] == 'YES' else 'NO'})")

        print("✅ Database migration completed successfully!")

    except Exception as e:
        print(f"❌ Error during migration: {e}")
    finally:
        if 'conn' in locals() and conn:
            await conn.close()
            print("🔌 Database connection closed")

if __name__ == "__main__":
    print("🚀 Starting database migration: Add recording URL columns")
    print("============================================================")
    asyncio.run(add_recording_url_columns())
    print("============================================================")
    print("🎉 Migration completed!")
