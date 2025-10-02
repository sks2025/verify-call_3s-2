#!/usr/bin/env python3
"""
Test script to verify admin endpoint is accessible
"""

import requests
import json

def test_admin_endpoint():
    """Test if admin endpoint is accessible"""
    
    print("Testing Admin Endpoint Accessibility")
    print("=" * 50)
    
    # Test different possible URLs
    base_urls = [
        "http://localhost:5000",
        "http://localhost:5000",
        "http://127.0.0.1:5000",
        "http://127.0.0.1:5000"
    ]
    
    admin_endpoints = [
        "/api/v1/admin/login",
        "/api/admin/login",
        "/admin/login"
    ]
    
    for base_url in base_urls:
        print(f"\nTesting base URL: {base_url}")
        
        # Test if server is running
        try:
            response = requests.get(base_url, timeout=5)
            print(f"  ✅ Server responding (status: {response.status_code})")
        except requests.exceptions.ConnectionError:
            print(f"  ❌ Server not responding")
            continue
        except Exception as e:
            print(f"  ❌ Error: {e}")
            continue
        
        # Test admin endpoints
        for endpoint in admin_endpoints:
            full_url = base_url + endpoint
            try:
                response = requests.post(
                    full_url,
                    json={"email": "admin@gmail.com", "password": "Admin@123"},
                    headers={"Content-Type": "application/json"},
                    timeout=5
                )
                print(f"  ✅ {endpoint} - Status: {response.status_code}")
                if response.status_code == 200:
                    print(f"     Response: {response.json()}")
                else:
                    print(f"     Error: {response.text}")
            except requests.exceptions.ConnectionError:
                print(f"  ❌ {endpoint} - Connection error")
            except Exception as e:
                print(f"  ❌ {endpoint} - Error: {e}")

def test_correct_endpoint():
    """Test the correct admin endpoint"""
    
    print("\n" + "=" * 50)
    print("Testing Correct Admin Login Endpoint")
    print("=" * 50)
    
    url = "http://localhost:5000/api/v1/admin/login"
    data = {
        "email": "admin@gmail.com",
        "password": "Admin@123"
    }
    
    try:
        print(f"URL: {url}")
        print(f"Data: {json.dumps(data, indent=2)}")
        
        response = requests.post(
            url,
            json=data,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Admin login successful!")
            print(f"Response: {json.dumps(result, indent=2)}")
            return True
        else:
            print(f"❌ Admin login failed!")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure backend is running on port 5000")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    test_admin_endpoint()
    test_correct_endpoint()
