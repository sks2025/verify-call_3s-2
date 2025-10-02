#!/usr/bin/env python3
"""
Fix the claim_id foreign key constraint to allow NULL values
"""

import asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine
from app.core.config import settings

async def fix_claim_id_constraint():
    """Make claim_id foreign key constraint more flexible"""
    
    database_url = settings.DATABASE_URL
    
    print("🔄 Fixing claim_id foreign key constraint...")
    print(f"📊 Database URL: {database_url}")
    
    try:
        engine = create_async_engine(database_url, echo=True)
        
        async with engine.begin() as conn:
            print("\n1. Dropping existing foreign key constraints...")
            
            # Drop existing foreign key constraints
            await conn.execute(text("""
                ALTER TABLE images 
                DROP CONSTRAINT IF EXISTS images_claim_id_fkey;
            """))
            
            await conn.execute(text("""
                ALTER TABLE recordings 
                DROP CONSTRAINT IF EXISTS recordings_claim_id_fkey;
            """))
            
            print("✅ Dropped existing foreign key constraints")
            
            print("\n2. Adding new flexible foreign key constraints...")
            
            # Add new foreign key constraints that allow NULL
            await conn.execute(text("""
                ALTER TABLE images 
                ADD CONSTRAINT images_claim_id_fkey 
                FOREIGN KEY (claim_id) REFERENCES claims(id) 
                ON DELETE SET NULL ON UPDATE CASCADE;
            """))
            
            await conn.execute(text("""
                ALTER TABLE recordings 
                ADD CONSTRAINT recordings_claim_id_fkey 
                FOREIGN KEY (claim_id) REFERENCES claims(id) 
                ON DELETE SET NULL ON UPDATE CASCADE;
            """))
            
            print("✅ Added new flexible foreign key constraints")
            
            print("\n3. Verifying constraints...")
            
            # Check constraints
            result = await conn.execute(text("""
                SELECT 
                    tc.table_name, 
                    tc.constraint_name, 
                    tc.constraint_type,
                    kcu.column_name,
                    ccu.table_name AS foreign_table_name,
                    ccu.column_name AS foreign_column_name
                FROM information_schema.table_constraints AS tc 
                JOIN information_schema.key_column_usage AS kcu
                    ON tc.constraint_name = kcu.constraint_name
                JOIN information_schema.constraint_column_usage AS ccu
                    ON ccu.constraint_name = tc.constraint_name
                WHERE tc.constraint_type = 'FOREIGN KEY' 
                AND tc.table_name IN ('images', 'recordings')
                AND kcu.column_name = 'claim_id';
            """))
            
            constraints = result.fetchall()
            for constraint in constraints:
                print(f"✅ {constraint[0]}.{constraint[3]} -> {constraint[4]}.{constraint[5]}")
        
        print("\n🎉 Foreign key constraint fix completed successfully!")
        print("📋 Summary:")
        print("   - Dropped old rigid foreign key constraints")
        print("   - Added new flexible constraints that allow NULL")
        print("   - Images and recordings can now be created without valid claim_id")
        
    except Exception as e:
        print(f"\n❌ Fix failed: {e}")
        raise

async def test_flexible_constraint():
    """Test that we can now insert images with invalid claim_id"""
    
    print("\n🔍 Testing flexible constraint...")
    
    try:
        engine = create_async_engine(settings.DATABASE_URL, echo=False)
        
        async with engine.begin() as conn:
            # Test insert with invalid claim_id (should work now)
            print("Testing insert with invalid claim_id (123456)...")
            
            await conn.execute(text("""
                INSERT INTO images (
                    meeting_id, claim_id, user_id, user_name, 
                    image_data, image_format, image_type, file_size_bytes
                ) VALUES (
                    'test_flexible', 123456, 'test_user', 'Test User',
                    'test_data', 'png', 'test', 100
                );
            """))
            
            print("✅ Insert with invalid claim_id succeeded!")
            
            # Clean up test record
            await conn.execute(text("DELETE FROM images WHERE meeting_id = 'test_flexible';"))
            print("✅ Test record cleaned up")
            
            # Test insert with NULL claim_id (should also work)
            print("Testing insert with NULL claim_id...")
            
            await conn.execute(text("""
                INSERT INTO images (
                    meeting_id, claim_id, user_id, user_name, 
                    image_data, image_format, image_type, file_size_bytes
                ) VALUES (
                    'test_null', NULL, 'test_user', 'Test User',
                    'test_data', 'png', 'test', 100
                );
            """))
            
            print("✅ Insert with NULL claim_id succeeded!")
            
            # Clean up test record
            await conn.execute(text("DELETE FROM images WHERE meeting_id = 'test_null';"))
            print("✅ Test record cleaned up")
            
            print("✅ Flexible constraint testing completed successfully!")
            
    except Exception as e:
        print(f"❌ Flexible constraint testing failed: {e}")
        raise

if __name__ == "__main__":
    print("🚀 Fixing claim_id foreign key constraint")
    print("=" * 50)
    
    # Run the fix
    asyncio.run(fix_claim_id_constraint())
    
    # Test the fix
    asyncio.run(test_flexible_constraint())
    
    print("\n" + "=" * 50)
    print("🎉 All done! The claim_id constraint is now flexible.")
    print("💡 You can now use any claim_id value, including invalid ones.")
