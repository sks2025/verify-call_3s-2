#!/usr/bin/env python3
"""
Database migration script to create locations table
"""

import asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine
from app.core.config import settings

async def create_locations_table():
    """Create locations table for storing doctor and patient locations"""
    
    database_url = settings.DATABASE_URL
    
    print("🔄 Creating locations table...")
    print(f"📊 Database URL: {database_url}")
    
    try:
        engine = create_async_engine(database_url, echo=True)
        
        async with engine.begin() as conn:
            print("\n1. Creating locations table...")
            
            # Create locations table
            await conn.execute(text("""
                CREATE TABLE IF NOT EXISTS locations (
                    id SERIAL PRIMARY KEY,
                    claim_id BIGINT REFERENCES claims(id) ON DELETE SET NULL,
                    meeting_id VARCHAR(50) REFERENCES webrtc_meetings(meeting_id) ON DELETE SET NULL,
                    user_id VARCHAR(100) NOT NULL,
                    user_name VARCHAR(100) NOT NULL,
                    user_role VARCHAR(20) NOT NULL,
                    latitude FLOAT NOT NULL,
                    longitude FLOAT NOT NULL,
                    accuracy FLOAT,
                    altitude FLOAT,
                    address TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """))
            
            print("✅ Created locations table")
            
            print("\n2. Creating indexes for better performance...")
            
            # Create indexes
            await conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_locations_claim_id ON locations(claim_id);
            """))
            
            await conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_locations_user_id ON locations(user_id);
            """))
            
            await conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_locations_user_role ON locations(user_role);
            """))
            
            await conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_locations_timestamp ON locations(timestamp);
            """))
            
            print("✅ Created indexes for locations table")
            
            print("\n3. Verifying table structure...")
            
            # Check table structure
            result = await conn.execute(text("""
                SELECT column_name, data_type, is_nullable 
                FROM information_schema.columns 
                WHERE table_name = 'locations' 
                ORDER BY ordinal_position;
            """))
            
            columns = result.fetchall()
            if columns:
                print("✅ Locations table structure:")
                for column in columns:
                    print(f"   - {column[0]}: {column[1]} ({'NULL' if column[2] == 'YES' else 'NOT NULL'})")
            else:
                print("❌ Locations table not found")
        
        print("\n🎉 Database migration completed successfully!")
        print("📋 Summary:")
        print("   - Created locations table")
        print("   - Added foreign key relationships to claims and webrtc_meetings")
        print("   - Created indexes for better performance")
        print("   - Ready to store doctor and patient locations with claim_id")
        
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        print("🔧 Please check your database connection and try again.")
        raise

async def test_locations_table():
    """Test that we can insert and retrieve location data"""
    
    print("\n🔍 Testing locations table...")
    
    try:
        engine = create_async_engine(settings.DATABASE_URL, echo=False)
        
        async with engine.begin() as conn:
            # Test insert with claim_id
            print("Testing insert with claim_id (123456)...")
            
            await conn.execute(text("""
                INSERT INTO locations (
                    claim_id, meeting_id, user_id, user_name, user_role,
                    latitude, longitude, accuracy, altitude, address
                ) VALUES (
                    123456, 'test_meeting', 'doctor_001', 'Dr. Smith', 'doctor',
                    37.7749, -122.4194, 10.5, 50.0, 'San Francisco, CA'
                );
            """))
            
            await conn.execute(text("""
                INSERT INTO locations (
                    claim_id, meeting_id, user_id, user_name, user_role,
                    latitude, longitude, accuracy, altitude, address
                ) VALUES (
                    123456, 'test_meeting', 'patient_001', 'Patient', 'patient',
                    37.7849, -122.4094, 15.0, 45.0, 'San Francisco, CA'
                );
            """))
            
            print("✅ Insert with claim_id succeeded!")
            
            # Test retrieval
            result = await conn.execute(text("""
                SELECT id, claim_id, user_role, latitude, longitude, address 
                FROM locations 
                WHERE claim_id = 123456 
                ORDER BY user_role;
            """))
            
            locations = result.fetchall()
            print(f"✅ Retrieved {len(locations)} locations:")
            for location in locations:
                print(f"   - ID: {location[0]}, Claim: {location[1]}, Role: {location[2]}, Lat: {location[3]}, Lng: {location[4]}, Address: {location[5]}")
            
            # Clean up test records
            await conn.execute(text("DELETE FROM locations WHERE meeting_id = 'test_meeting';"))
            print("✅ Test records cleaned up")
            
            print("✅ Locations table testing completed successfully!")
            
    except Exception as e:
        print(f"❌ Locations table testing failed: {e}")
        raise

if __name__ == "__main__":
    print("🚀 Database Migration: Creating Locations Table")
    print("=" * 50)
    
    # Run the migration
    asyncio.run(create_locations_table())
    
    # Test the migration
    asyncio.run(test_locations_table())
    
    print("\n" + "=" * 50)
    print("🎉 All done! The locations table has been created.")
    print("💡 You can now save doctor and patient locations with claim_id.")
