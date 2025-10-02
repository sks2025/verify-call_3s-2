#!/usr/bin/env python3
"""
Script to add admin columns to the existing users table
"""

import asyncio
import sys
import os

# Add the backend directory to the Python path
sys.path.append(os.path.dirname(__file__))

from app.db.session import engine
from sqlalchemy import text

async def add_admin_columns():
    """Add role and is_active columns to users table"""
    
    print("Adding admin columns to users table...")
    print("-" * 50)
    
    try:
        async with engine.begin() as conn:
            # Add role column with default value 'user'
            print("Adding 'role' column...")
            await conn.execute(
                text("ALTER TABLE users ADD COLUMN IF NOT EXISTS role VARCHAR(20) DEFAULT 'user'")
            )
            
            # Add is_active column with default value true
            print("Adding 'is_active' column...")
            await conn.execute(
                text("ALTER TABLE users ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT true")
            )
            
            # Update existing users to have 'user' role
            print("Updating existing users to 'user' role...")
            await conn.execute(
                text("UPDATE users SET role = 'user' WHERE role IS NULL")
            )
            
            # Update existing users to be active
            print("Updating existing users to be active...")
            await conn.execute(
                text("UPDATE users SET is_active = true WHERE is_active IS NULL")
            )
            
            print("✅ Admin columns added successfully!")
            return True
            
    except Exception as e:
        print(f"❌ Error adding admin columns: {e}")
        return False

async def verify_columns():
    """Verify that the columns were added correctly"""
    
    print("\n" + "=" * 50)
    print("Verifying admin columns...")
    
    try:
        async with engine.begin() as conn:
            # Check if columns exist
            result = await conn.execute(
                text("""
                SELECT column_name, data_type, column_default 
                FROM information_schema.columns 
                WHERE table_name = 'users' 
                AND column_name IN ('role', 'is_active')
                ORDER BY column_name
                """)
            )
            
            columns = result.fetchall()
            
            if len(columns) == 2:
                print("✅ Both admin columns found:")
                for column in columns:
                    print(f"  - {column[0]}: {column[1]} (default: {column[2]})")
                return True
            else:
                print(f"❌ Expected 2 columns, found {len(columns)}")
                for column in columns:
                    print(f"  - {column[0]}: {column[1]} (default: {column[2]})")
                return False
                
    except Exception as e:
        print(f"❌ Error verifying columns: {e}")
        return False

async def main():
    """Main function"""
    print("Database Schema Update Script")
    print("=" * 50)
    
    # Add admin columns
    success = await add_admin_columns()
    
    if success:
        # Verify columns
        await verify_columns()
        
        print("\n" + "=" * 50)
        print("🎉 Database schema updated successfully!")
        print("\nYou can now:")
        print("1. Run the admin user creation script")
        print("2. Use admin authentication features")
        print("3. Create admin users with role-based access")
    else:
        print("\n❌ Database schema update failed!")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
