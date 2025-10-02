#!/usr/bin/env python3
"""
Test script to verify admin login functionality
"""

import asyncio
import sys
import os
from passlib.context import CryptContext
from sqlalchemy import select

# Add the backend directory to the Python path
sys.path.append(os.path.dirname(__file__))

from app.db.session import get_session
from app.db.models import User

# Password hashing
pwd_context = CryptContext(
    schemes=["bcrypt"], 
    deprecated="auto",
    bcrypt__rounds=12
)

async def test_admin_login():
    """Test admin login by verifying credentials"""
    
    print("Testing Admin Login Functionality")
    print("=" * 50)
    
    admin_email = "admin@gmail.com"
    admin_password = "Admin@123"
    
    async for session in get_session():
        try:
            # Find admin user
            result = await session.execute(
                select(User).where(User.email == admin_email, User.role == "admin")
            )
            admin_user = result.scalar_one_or_none()
            
            if not admin_user:
                print("❌ Admin user not found!")
                return False
            
            print(f"✅ Admin user found:")
            print(f"   ID: {admin_user.id}")
            print(f"   Email: {admin_user.email}")
            print(f"   Role: {admin_user.role}")
            print(f"   Active: {admin_user.is_active}")
            
            # Test password verification
            password_valid = pwd_context.verify(admin_password, admin_user.password)
            
            if password_valid:
                print("✅ Password verification successful!")
                print("\n🎉 Admin login test passed!")
                print("\nAdmin credentials:")
                print(f"   Email: {admin_email}")
                print(f"   Password: {admin_password}")
                print("\nYou can now:")
                print("1. Start the backend server")
                print("2. Start the frontend server")
                print("3. Navigate to http://localhost:3000/admin/login")
                print("4. Login with the above credentials")
                print("5. Access the admin dashboard")
                return True
            else:
                print("❌ Password verification failed!")
                return False
                
        except Exception as e:
            print(f"❌ Error testing admin login: {e}")
            return False
        finally:
            await session.close()

async def main():
    """Main function"""
    success = await test_admin_login()
    
    if not success:
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
