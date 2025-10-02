#!/usr/bin/env python3
"""
Database migration script to fix media_location_data table structure
This script adds the missing columns to match the model definition
"""

import asyncio
import asyncpg
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def fix_media_location_table():
    """Fix the media_location_data table structure"""
    
    # Database connection parameters
    db_url = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/verifycall")
    
    try:
        # Connect to database
        conn = await asyncpg.connect(db_url)
        print("Connected to database successfully")
        
        # Check if table exists
        table_exists = await conn.fetchval("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = 'media_location_data'
            );
        """)
        
        if not table_exists:
            print("Creating media_location_data table...")
            await conn.execute("""
                CREATE TABLE media_location_data (
                    id SERIAL PRIMARY KEY,
                    claim_number VARCHAR(100),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            print("✅ Table created successfully")
        else:
            print("✅ Table already exists")
        
        # Check current columns
        columns = await conn.fetch("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'media_location_data'
            ORDER BY ordinal_position;
        """)
        
        print("\nCurrent columns:")
        existing_columns = set()
        for col in columns:
            print(f"  - {col['column_name']} ({col['data_type']})")
            existing_columns.add(col['column_name'])
        
        # Add missing columns
        columns_to_add = [
            ("patient_latitude", "DOUBLE PRECISION"),
            ("patient_longitude", "DOUBLE PRECISION"),
            ("patient_address", "TEXT"),
            ("patient_timestamp", "TIMESTAMP"),
            ("patient_accuracy", "DOUBLE PRECISION"),
            ("doctor_latitude", "DOUBLE PRECISION"),
            ("doctor_longitude", "DOUBLE PRECISION"),
            ("doctor_address", "TEXT"),
            ("doctor_timestamp", "TIMESTAMP"),
            ("doctor_accuracy", "DOUBLE PRECISION"),
            ("distance_kilometers", "DOUBLE PRECISION"),
            ("distance_miles", "DOUBLE PRECISION"),
            ("status", "VARCHAR(50)"),
            ("captured_at", "TIMESTAMP"),
            ("last_updated", "TIMESTAMP")
        ]
        
        print("\nAdding missing columns...")
        for column_name, data_type in columns_to_add:
            if column_name not in existing_columns:
                try:
                    await conn.execute(f"""
                        ALTER TABLE media_location_data 
                        ADD COLUMN {column_name} {data_type};
                    """)
                    print(f"  ✅ Added column: {column_name}")
                except Exception as e:
                    print(f"  ❌ Failed to add column {column_name}: {e}")
            else:
                print(f"  ℹ️  Column already exists: {column_name}")
        
        # Check final structure
        print("\nFinal table structure:")
        final_columns = await conn.fetch("""
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns 
            WHERE table_name = 'media_location_data'
            ORDER BY ordinal_position;
        """)
        
        for col in final_columns:
            nullable = "NULL" if col['is_nullable'] == 'YES' else "NOT NULL"
            print(f"  - {col['column_name']} ({col['data_type']}) {nullable}")
        
        print("\n✅ Database migration completed successfully!")
        
    except Exception as e:
        print(f"❌ Error during migration: {e}")
        raise
    finally:
        if 'conn' in locals():
            await conn.close()
            print("Database connection closed")

async def main():
    """Main function"""
    print("Media Location Data Table Migration")
    print("=" * 40)
    print("This script will fix the media_location_data table structure")
    print("to match the model definition.\n")
    
    try:
        await fix_media_location_table()
        print("\n🎉 Migration completed successfully!")
        print("The PDF API should now work without column errors.")
    except Exception as e:
        print(f"\n💥 Migration failed: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
