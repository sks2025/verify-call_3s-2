#!/usr/bin/env python3
"""
Direct database script to create an admin user
This script directly inserts an admin user into the database
"""

import asyncio
import sys
import os
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert

# Add the backend directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from app.db.session import get_session
from app.db.models import User

# Password hashing
pwd_context = CryptContext(
    schemes=["bcrypt"], 
    deprecated="auto",
    bcrypt__rounds=12
)

# Admin credentials
ADMIN_EMAIL = "admin@gmail.com"
ADMIN_PASSWORD = "Admin@123"

async def create_admin_user():
    """Create admin user directly in the database"""
    
    print("Creating admin user directly in database...")
    print(f"Email: {ADMIN_EMAIL}")
    print(f"Password: {ADMIN_PASSWORD}")
    print("-" * 50)
    
    async for session in get_session():
        try:
            # Check if admin already exists
            result = await session.execute(
                select(User).where(User.email == ADMIN_EMAIL)
            )
            existing_user = result.scalar_one_or_none()
            
            if existing_user:
                print(f"✅ Admin user already exists!")
                print(f"ID: {existing_user.id}")
                print(f"Email: {existing_user.email}")
                print(f"Role: {existing_user.role}")
                print(f"Active: {existing_user.is_active}")
                
                # Update existing user to admin if needed
                if existing_user.role != "admin":
                    existing_user.role = "admin"
                    existing_user.is_active = True
                    await session.commit()
                    print("✅ Updated existing user to admin role")
                
                return True
            
            # Hash the password
            hashed_password = pwd_context.hash(ADMIN_PASSWORD)
            
            # Create new admin user
            stmt = insert(User).values(
                email=ADMIN_EMAIL,
                password=hashed_password,
                role="admin",
                is_active=True
            ).returning(User.id, User.email, User.role, User.is_active)
            
            result = await session.execute(stmt)
            new_admin = result.fetchone()
            await session.commit()
            
            print("✅ Admin user created successfully!")
            print(f"ID: {new_admin.id}")
            print(f"Email: {new_admin.email}")
            print(f"Role: {new_admin.role}")
            print(f"Active: {new_admin.is_active}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error creating admin user: {e}")
            await session.rollback()
            return False
        finally:
            await session.close()

async def test_admin_user():
    """Test that the admin user can be retrieved"""
    
    print("\n" + "=" * 50)
    print("Testing admin user retrieval...")
    
    async for session in get_session():
        try:
            result = await session.execute(
                select(User).where(User.email == ADMIN_EMAIL, User.role == "admin")
            )
            admin_user = result.scalar_one_or_none()
            
            if admin_user:
                print("✅ Admin user found in database!")
                print(f"ID: {admin_user.id}")
                print(f"Email: {admin_user.email}")
                print(f"Role: {admin_user.role}")
                print(f"Active: {admin_user.is_active}")
                print(f"Created: {admin_user.created_at}")
                return True
            else:
                print("❌ Admin user not found in database")
                return False
                
        except Exception as e:
            print(f"❌ Error testing admin user: {e}")
            return False
        finally:
            await session.close()

async def main():
    """Main function"""
    print("Direct Admin User Creation Script")
    print("=" * 50)
    
    # Create admin user
    success = await create_admin_user()
    
    if success:
        # Test admin user
        await test_admin_user()
        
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

if __name__ == "__main__":
    asyncio.run(main())
