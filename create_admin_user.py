#!/usr/bin/env python3
"""
Script to create an admin user with specified credentials
"""

import requests
import json
import sys

# Configuration
API_BASE_URL = "http://localhost:5000/api/v1"
ADMIN_EMAIL = "admin@gmail.com"
ADMIN_PASSWORD = "Admin@123"
ADMIN_CODE = "admin123"  # Default admin signup code

def create_admin_user():
    """Create admin user using the admin signup API"""
    
    print("Creating admin user...")
    print(f"Email: {ADMIN_EMAIL}")
    print(f"Password: {ADMIN_PASSWORD}")
    print(f"Admin Code: {ADMIN_CODE}")
    print("-" * 50)
    
    signup_data = {
        "email": ADMIN_EMAIL,
        "password": ADMIN_PASSWORD,
        "admin_code": ADMIN_CODE
    }
    
    try:
        print("Sending request to admin signup endpoint...")
        response = requests.post(
            f"{API_BASE_URL}/admin/signup",
            json=signup_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Response Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Admin user created successfully!")
            print(f"Admin ID: {result['admin']['id']}")
            print(f"Email: {result['admin']['email']}")
            print(f"Role: {result['admin']['role']}")
            print(f"Active: {result['admin']['is_active']}")
            print(f"Access Token: {result['access_token'][:50]}...")
            return True
        else:
            error_data = response.json()
            print(f"❌ Error creating admin user: {error_data.get('detail', 'Unknown error')}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Error: Cannot connect to the server.")
        print("Make sure the backend server is running on http://localhost:5000")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_admin_login():
    """Test admin login with the created credentials"""
    
    print("\n" + "=" * 50)
    print("Testing admin login...")
    
    login_data = {
        "email": ADMIN_EMAIL,
        "password": ADMIN_PASSWORD
    }
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/admin/login",
            json=login_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Admin login successful!")
            print(f"Welcome: {result['admin']['email']}")
            return True
        else:
            error_data = response.json()
            print(f"❌ Login failed: {error_data.get('detail', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ Login test error: {e}")
        return False

if __name__ == "__main__":
    print("Admin User Creation Script")
    print("=" * 50)
    
    # Create admin user
    success = create_admin_user()
    
    if success:
        # Test login
        test_admin_login()
        
        print("\n" + "=" * 50)
        print("🎉 Admin user setup complete!")
        print("\nYou can now:")
        print("1. Use the admin login in your frontend app")
        print("2. Access the admin dashboard")
        print("3. Use these credentials:")
        print(f"   Email: {ADMIN_EMAIL}")
        print(f"   Password: {ADMIN_PASSWORD}")
        print("\nFrontend admin login URL: http://localhost:3000/admin/login")
        print("Frontend admin dashboard URL: http://localhost:3000/admin/dashboard")
    else:
        print("\n❌ Admin user creation failed!")
        sys.exit(1)
