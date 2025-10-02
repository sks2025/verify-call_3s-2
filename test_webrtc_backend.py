#!/usr/bin/env python3
"""
Test script for WebRTC backend functionality
"""

import asyncio
import aiohttp
import json
import sys
import os

# Add the backend app to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

API_BASE_URL = "http://localhost:5000/api/webrtc"

async def test_create_meeting():
    """Test meeting creation"""
    print("🧪 Testing meeting creation...")
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.post(f"{API_BASE_URL}/meetings/create", json={
                "meeting_name": "Test Meeting",
                "user_name": "Test User",
                "user_email": "test@example.com",
                "is_private": False,
                "max_participants": 10
            }) as response:
                if response.status == 200:
                    meeting = await response.json()
                    print(f"✅ Meeting created successfully!")
                    print(f"   Meeting ID: {meeting['meeting_id']}")
                    print(f"   Meeting Name: {meeting['meeting_name']}")
                    return meeting['meeting_id']
                else:
                    print(f"❌ Failed to create meeting: {response.status}")
                    return None
        except Exception as e:
            print(f"❌ Error creating meeting: {e}")
            return None

async def test_get_meeting_info(meeting_id):
    """Test getting meeting information"""
    print(f"\n🧪 Testing get meeting info for {meeting_id}...")
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(f"{API_BASE_URL}/meetings/{meeting_id}/info") as response:
                if response.status == 200:
                    meeting_info = await response.json()
                    print(f"✅ Meeting info retrieved successfully!")
                    print(f"   Status: {meeting_info['status']}")
                    print(f"   Created by: {meeting_info['created_by']}")
                    return True
                else:
                    print(f"❌ Failed to get meeting info: {response.status}")
                    return False
        except Exception as e:
            print(f"❌ Error getting meeting info: {e}")
            return False

async def test_get_participants(meeting_id):
    """Test getting meeting participants"""
    print(f"\n🧪 Testing get participants for {meeting_id}...")
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(f"{API_BASE_URL}/meetings/{meeting_id}/participants") as response:
                if response.status == 200:
                    participants = await response.json()
                    print(f"✅ Participants retrieved successfully!")
                    print(f"   Participant count: {len(participants)}")
                    return True
                else:
                    print(f"❌ Failed to get participants: {response.status}")
                    return False
        except Exception as e:
            print(f"❌ Error getting participants: {e}")
            return False

async def test_health_check():
    """Test health check endpoint"""
    print(f"\n🧪 Testing health check...")
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(f"{API_BASE_URL}/health") as response:
                if response.status == 200:
                    health = await response.json()
                    print(f"✅ Health check passed!")
                    print(f"   Status: {health['status']}")
                    print(f"   Active connections: {health['active_connections']}")
                    print(f"   Active meetings: {health['active_meetings']}")
                    return True
                else:
                    print(f"❌ Health check failed: {response.status}")
                    return False
        except Exception as e:
            print(f"❌ Error in health check: {e}")
            return False

async def test_stats():
    """Test stats endpoint"""
    print(f"\n🧪 Testing stats endpoint...")
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(f"{API_BASE_URL}/stats") as response:
                if response.status == 200:
                    stats = await response.json()
                    print(f"✅ Stats retrieved successfully!")
                    print(f"   Active connections: {stats['active_connections']}")
                    print(f"   Active meetings: {stats['active_meetings']}")
                    print(f"   Total participants: {stats['total_participants']}")
                    return True
                else:
                    print(f"❌ Failed to get stats: {response.status}")
                    return False
        except Exception as e:
            print(f"❌ Error getting stats: {e}")
            return False

async def test_end_meeting(meeting_id):
    """Test ending a meeting"""
    print(f"\n🧪 Testing end meeting for {meeting_id}...")
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.delete(f"{API_BASE_URL}/meetings/{meeting_id}?ended_by=test_user") as response:
                if response.status == 200:
                    result = await response.json()
                    print(f"✅ Meeting ended successfully!")
                    print(f"   Message: {result['message']}")
                    return True
                else:
                    print(f"❌ Failed to end meeting: {response.status}")
                    return False
        except Exception as e:
            print(f"❌ Error ending meeting: {e}")
            return False

async def main():
    """Main test function"""
    print("🚀 Starting WebRTC Backend Tests")
    print("=" * 50)
    
    # Test health check first
    health_ok = await test_health_check()
    if not health_ok:
        print("\n❌ Backend server is not running or not accessible")
        print("Please start the backend server first:")
        print("cd backend && python start_webrtc_server.py")
        return
    
    # Test meeting creation
    meeting_id = await test_create_meeting()
    if not meeting_id:
        print("\n❌ Cannot continue tests without a meeting ID")
        return
    
    # Test other endpoints
    await test_get_meeting_info(meeting_id)
    await test_get_participants(meeting_id)
    await test_stats()
    
    # Test ending the meeting
    await test_end_meeting(meeting_id)
    
    print("\n" + "=" * 50)
    print("🎉 All tests completed!")
    print("\nTo test WebSocket functionality, you can:")
    print("1. Start the backend server: cd backend && python start_webrtc_server.py")
    print("2. Open the frontend: cd frontend && npm start")
    print("3. Navigate to /video-call-demo to test the WebRTC functionality")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Tests interrupted by user")
    except Exception as e:
        print(f"\n❌ Test error: {e}")
        sys.exit(1)
