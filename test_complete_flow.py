#!/usr/bin/env python3
"""
Complete test script for WebRTC functionality
Tests both backend and frontend integration
"""

import asyncio
import aiohttp
import json
import sys
import os
import time
import webbrowser
from datetime import datetime

# Test configuration
MOCK_SERVER_URL = "http://localhost:8001/api/webrtc"
FRONTEND_URL = "http://localhost:3000"  # React dev server
TEST_HTML_FILE = "test_frontend_webrtc.html"

class WebRTCTester:
    def __init__(self):
        self.session = None
        self.test_results = []
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    def log_test(self, test_name: str, success: bool, message: str = ""):
        """Log test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        result = {
            "test": test_name,
            "success": success,
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        print(f"{status} {test_name}: {message}")
        return success
    
    async def test_health_check(self):
        """Test health check endpoint"""
        try:
            async with self.session.get(f"{MOCK_SERVER_URL}/health") as response:
                if response.status == 200:
                    data = await response.json()
                    return self.log_test(
                        "Health Check", 
                        True, 
                        f"Server healthy, {data['active_meetings']} meetings"
                    )
                else:
                    return self.log_test("Health Check", False, f"Status: {response.status}")
        except Exception as e:
            return self.log_test("Health Check", False, str(e))
    
    async def test_create_meeting(self):
        """Test meeting creation"""
        try:
            meeting_data = {
                "meeting_name": "Test Medical Verification",
                "user_name": "Dr. Test User",
                "user_email": "doctor@test.com",
                "is_private": False,
                "max_participants": 10
            }
            
            async with self.session.post(
                f"{MOCK_SERVER_URL}/meetings/create",
                json=meeting_data
            ) as response:
                if response.status == 200:
                    meeting = await response.json()
                    self.meeting_id = meeting['meeting_id']
                    return self.log_test(
                        "Create Meeting", 
                        True, 
                        f"Meeting {self.meeting_id} created"
                    )
                else:
                    return self.log_test("Create Meeting", False, f"Status: {response.status}")
        except Exception as e:
            return self.log_test("Create Meeting", False, str(e))
    
    async def test_get_meeting_info(self):
        """Test getting meeting information"""
        if not hasattr(self, 'meeting_id'):
            return self.log_test("Get Meeting Info", False, "No meeting ID available")
            
        try:
            async with self.session.get(f"{MOCK_SERVER_URL}/meetings/{self.meeting_id}/info") as response:
                if response.status == 200:
                    meeting_info = await response.json()
                    return self.log_test(
                        "Get Meeting Info", 
                        True, 
                        f"Meeting {meeting_info['meeting_name']} retrieved"
                    )
                else:
                    return self.log_test("Get Meeting Info", False, f"Status: {response.status}")
        except Exception as e:
            return self.log_test("Get Meeting Info", False, str(e))
    
    async def test_get_participants(self):
        """Test getting meeting participants"""
        if not hasattr(self, 'meeting_id'):
            return self.log_test("Get Participants", False, "No meeting ID available")
            
        try:
            async with self.session.get(f"{MOCK_SERVER_URL}/meetings/{self.meeting_id}/participants") as response:
                if response.status == 200:
                    participants = await response.json()
                    return self.log_test(
                        "Get Participants", 
                        True, 
                        f"{len(participants)} participants"
                    )
                else:
                    return self.log_test("Get Participants", False, f"Status: {response.status}")
        except Exception as e:
            return self.log_test("Get Participants", False, str(e))
    
    async def test_get_stats(self):
        """Test getting server statistics"""
        try:
            async with self.session.get(f"{MOCK_SERVER_URL}/stats") as response:
                if response.status == 200:
                    stats = await response.json()
                    return self.log_test(
                        "Get Stats", 
                        True, 
                        f"{stats['active_meetings']} active meetings"
                    )
                else:
                    return self.log_test("Get Stats", False, f"Status: {response.status}")
        except Exception as e:
            return self.log_test("Get Stats", False, str(e))
    
    async def test_end_meeting(self):
        """Test ending a meeting"""
        if not hasattr(self, 'meeting_id'):
            return self.log_test("End Meeting", False, "No meeting ID available")
            
        try:
            async with self.session.delete(f"{MOCK_SERVER_URL}/meetings/{self.meeting_id}?ended_by=test_user") as response:
                if response.status == 200:
                    result = await response.json()
                    return self.log_test(
                        "End Meeting", 
                        True, 
                        result['message']
                    )
                else:
                    return self.log_test("End Meeting", False, f"Status: {response.status}")
        except Exception as e:
            return self.log_test("End Meeting", False, str(e))
    
    def generate_meeting_links(self):
        """Generate meeting links for testing"""
        if not hasattr(self, 'meeting_id'):
            return None, None
            
        base_url = "http://localhost:3000"  # Frontend URL
        patient_link = f"{base_url}/video-call?meeting={self.meeting_id}&role=patient&claim=123"
        doctor_link = f"{base_url}/video-call?meeting={self.meeting_id}&role=doctor&claim=123"
        
        return patient_link, doctor_link
    
    def print_summary(self):
        """Print test summary"""
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result['success'])
        failed_tests = total_tests - passed_tests
        
        print("\n" + "="*60)
        print("🧪 WEBRTC TEST SUMMARY")
        print("="*60)
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            print("\n❌ Failed Tests:")
            for result in self.test_results:
                if not result['success']:
                    print(f"  - {result['test']}: {result['message']}")
        
        print("\n📋 Meeting Links Generated:")
        patient_link, doctor_link = self.generate_meeting_links()
        if patient_link and doctor_link:
            print(f"👤 Patient Link: {patient_link}")
            print(f"👨‍⚕️ Doctor Link: {doctor_link}")
        
        print("\n🚀 Next Steps:")
        print("1. Open the test HTML file in your browser")
        print("2. Test the frontend functionality")
        print("3. Start the React frontend: cd frontend && npm start")
        print("4. Navigate to a claim form and test the video call button")

async def main():
    """Main test function"""
    print("🚀 Starting Complete WebRTC Test Suite")
    print("="*60)
    
    async with WebRTCTester() as tester:
        # Run all tests
        await tester.test_health_check()
        await tester.test_create_meeting()
        await tester.test_get_meeting_info()
        await tester.test_get_participants()
        await tester.test_get_stats()
        await tester.test_end_meeting()
        
        # Print summary
        tester.print_summary()
        
        # Open test HTML file
        html_path = os.path.abspath(TEST_HTML_FILE)
        if os.path.exists(html_path):
            print(f"\n🌐 Opening test HTML file: {html_path}")
            webbrowser.open(f"file://{html_path}")
        else:
            print(f"\n⚠️  Test HTML file not found: {html_path}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Tests interrupted by user")
    except Exception as e:
        print(f"\n❌ Test error: {e}")
        sys.exit(1)
