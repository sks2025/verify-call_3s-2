#!/usr/bin/env python3
"""
Test WebSocket connection to the backend
"""

import asyncio
import websockets
import json

async def test_websocket():
    """Test WebSocket connection"""
    uri = "ws://localhost:5000/api/webrtc/ws/a104408c/test_user"
    
    print(f"🔗 Testing WebSocket connection to: {uri}")
    
    try:
        async with websockets.connect(uri) as websocket:
            print("✅ WebSocket connection successful!")
            
            # Send a test message
            test_message = {
                "type": "ping",
                "data": {"message": "Hello from test client"}
            }
            
            await websocket.send(json.dumps(test_message))
            print("📤 Test message sent")
            
            # Wait for response
            try:
                response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                print(f"📥 Response received: {response}")
            except asyncio.TimeoutError:
                print("⏰ No response received within 5 seconds")
            
    except websockets.exceptions.ConnectionClosed as e:
        print(f"❌ WebSocket connection closed: {e}")
    except websockets.exceptions.InvalidURI as e:
        print(f"❌ Invalid WebSocket URI: {e}")
    except Exception as e:
        print(f"❌ WebSocket connection failed: {e}")

if __name__ == "__main__":
    print("🧪 WebSocket Connection Test")
    print("=" * 40)
    asyncio.run(test_websocket())
