#!/usr/bin/env python3
"""
Test script for Admin Authentication APIs
Run this script to test the admin signup and login endpoints
"""

import requests
import json

# Base URL for the API
BASE_URL = "http://localhost:5000/api/v1"

def test_admin_signup():
    """Test admin signup endpoint"""
    print("Testing Admin Signup...")
    
    signup_data = {
        "email": "admin@example.com",
        "password": "adminpassword123",
        "admin_code": "admin123"  # Default admin signup code
    }
    
    try:
        response = requests.post(f"{BASE_URL}/admin/signup", json=signup_data)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.json() if response.status_code == 200 else None
    except Exception as e:
        print(f"Error: {e}")
        return None

def test_admin_login():
    """Test admin login endpoint"""
    print("\nTesting Admin Login...")
    
    login_data = {
        "email": "admin@example.com",
        "password": "adminpassword123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/admin/login", json=login_data)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.json() if response.status_code == 200 else None
    except Exception as e:
        print(f"Error: {e}")
        return None

def test_admin_profile(token):
    """Test admin profile endpoint"""
    print("\nTesting Admin Profile...")
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    try:
        response = requests.get(f"{BASE_URL}/admin/me", headers=headers)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")

def test_admin_dashboard(token):
    """Test admin dashboard endpoint"""
    print("\nTesting Admin Dashboard...")
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    try:
        response = requests.get(f"{BASE_URL}/admin/dashboard", headers=headers)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")

def test_admin_logout():
    """Test admin logout endpoint"""
    print("\nTesting Admin Logout...")
    
    try:
        response = requests.post(f"{BASE_URL}/admin/logout")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    print("=" * 50)
    print("Admin Authentication API Test")
    print("=" * 50)
    
    # Test admin signup
    signup_result = test_admin_signup()
    
    if signup_result:
        access_token = signup_result.get("access_token")
        
        # Test admin login
        login_result = test_admin_login()
        if login_result:
            access_token = login_result.get("access_token")
        
        # Test protected endpoints
        if access_token:
            test_admin_profile(access_token)
            test_admin_dashboard(access_token)
    
    # Test logout
    test_admin_logout()
    
    print("\n" + "=" * 50)
    print("Test completed!")
    print("=" * 50)
