#!/usr/bin/env python3
"""
Start WebRTC-enabled FastAPI server
"""

import uvicorn
import asyncio
import os
import sys
from pathlib import Path

# Add the app directory to Python path
sys.path.append(str(Path(__file__).parent))

from app.main import app

async def main():
    """Main function to start the server"""
    print("🚀 Starting WebRTC-enabled FastAPI server...")
    print("📡 WebSocket signaling server will be available at ws://localhost:5000/ws/")
    print("🌐 API documentation available at http://localhost:5000/docs")
    print("📊 WebRTC endpoints available at http://localhost:5000/api/webrtc/")
    
    # Configuration
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 5000))
    reload = os.getenv("RELOAD", "true").lower() == "true"
    
    # Start the server
    config = uvicorn.Config(
        app=app,
        host=host,
        port=port,
        reload=reload,
        log_level="info",
        access_log=True
    )
    
    server = uvicorn.Server(config)
    await server.serve()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)
