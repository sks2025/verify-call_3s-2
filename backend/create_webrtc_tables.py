#!/usr/bin/env python3
"""
Database migration script to create WebRTC tables
Run this script to add WebRTC meeting tables to your database
"""

import asyncio
import sys
import os
from sqlalchemy import text
from app.db.session import engine
from app.db.models import Base, WebRTCMeeting, WebRTCParticipant, WebRTCChatMessage, WebRTCConnectionLog

async def create_webrtc_tables():
    """Create WebRTC tables in the database"""
    try:
        print("Creating WebRTC tables...")
        
        async with engine.begin() as conn:
            # Create all tables (including new WebRTC tables)
            await conn.run_sync(Base.metadata.create_all)
            
            print("✅ WebRTC tables created successfully!")
            print("Created tables:")
            print("  - webrtc_meetings")
            print("  - webrtc_participants") 
            print("  - webrtc_chat_messages")
            print("  - webrtc_connection_logs")
            
    except Exception as e:
        print(f"❌ Error creating WebRTC tables: {e}")
        sys.exit(1)

async def check_tables():
    """Check if WebRTC tables exist"""
    try:
        async with engine.begin() as conn:
            # Check if webrtc_meetings table exists
            result = await conn.execute(text("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = 'webrtc_meetings'
                );
            """))
            
            exists = result.scalar()
            if exists:
                print("✅ WebRTC tables already exist")
                return True
            else:
                print("❌ WebRTC tables do not exist")
                return False
                
    except Exception as e:
        print(f"❌ Error checking tables: {e}")
        return False

async def drop_webrtc_tables():
    """Drop WebRTC tables (for testing/development)"""
    try:
        print("Dropping WebRTC tables...")
        
        async with engine.begin() as conn:
            # Drop tables in reverse order due to foreign key constraints
            await conn.execute(text("DROP TABLE IF EXISTS webrtc_connection_logs CASCADE"))
            await conn.execute(text("DROP TABLE IF EXISTS webrtc_chat_messages CASCADE"))
            await conn.execute(text("DROP TABLE IF EXISTS webrtc_participants CASCADE"))
            await conn.execute(text("DROP TABLE IF EXISTS webrtc_meetings CASCADE"))
            
            print("✅ WebRTC tables dropped successfully!")
            
    except Exception as e:
        print(f"❌ Error dropping WebRTC tables: {e}")
        sys.exit(1)

async def main():
    """Main function"""
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "create":
            await create_webrtc_tables()
        elif command == "check":
            await check_tables()
        elif command == "drop":
            await drop_webrtc_tables()
        elif command == "recreate":
            await drop_webrtc_tables()
            await create_webrtc_tables()
        else:
            print("Usage: python create_webrtc_tables.py [create|check|drop|recreate]")
            sys.exit(1)
    else:
        # Default action: create tables
        await create_webrtc_tables()

if __name__ == "__main__":
    asyncio.run(main())
