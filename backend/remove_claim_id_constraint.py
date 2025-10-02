#!/usr/bin/env python3
"""
Remove the claim_id foreign key constraint completely to allow any claim_id value
"""

import asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine
from app.core.config import settings

async def remove_claim_id_constraint():
    """Remove claim_id foreign key constraint completely"""
    
    database_url = settings.DATABASE_URL
    
    print("🔄 Removing claim_id foreign key constraint completely...")
    print(f"📊 Database URL: {database_url}")
    
    try:
        engine = create_async_engine(database_url, echo=True)
        
        async with engine.begin() as conn:
            print("\n1. Dropping foreign key constraints completely...")
            
            # Drop foreign key constraints completely
            await conn.execute(text("""
                ALTER TABLE images 
                DROP CONSTRAINT IF EXISTS images_claim_id_fkey;
            """))
            
            await conn.execute(text("""
                ALTER TABLE recordings 
                DROP CONSTRAINT IF EXISTS recordings_claim_id_fkey;
            """))
            
            print("✅ Dropped foreign key constraints completely")
            
            print("\n2. Verifying constraints are removed...")
            
            # Check that constraints are gone
            result = await conn.execute(text("""
                SELECT 
                    tc.table_name, 
                    tc.constraint_name, 
                    tc.constraint_type,
                    kcu.column_name
                FROM information_schema.table_constraints AS tc 
                JOIN information_schema.key_column_usage AS kcu
                    ON tc.constraint_name = kcu.constraint_name
                WHERE tc.constraint_type = 'FOREIGN KEY' 
                AND tc.table_name IN ('images', 'recordings')
                AND kcu.column_name = 'claim_id';
            """))
            
            constraints = result.fetchall()
            if constraints:
                print("⚠️ Some constraints still exist:")
                for constraint in constraints:
                    print(f"   - {constraint[0]}.{constraint[3]}: {constraint[1]}")
            else:
                print("✅ No foreign key constraints found for claim_id columns")
        
        print("\n🎉 Foreign key constraint removal completed successfully!")
        print("📋 Summary:")
        print("   - Removed all foreign key constraints on claim_id columns")
        print("   - Images and recordings can now use any claim_id value")
        print("   - No validation against claims table")
        
    except Exception as e:
        print(f"\n❌ Removal failed: {e}")
        raise

async def test_no_constraint():
    """Test that we can now insert images with any claim_id"""
    
    print("\n🔍 Testing without foreign key constraint...")
    
    try:
        engine = create_async_engine(settings.DATABASE_URL, echo=False)
        
        async with engine.begin() as conn:
            # Test insert with invalid claim_id (should work now)
            print("Testing insert with invalid claim_id (123456)...")
            
            await conn.execute(text("""
                INSERT INTO images (
                    meeting_id, claim_id, user_id, user_name, 
                    image_data, image_format, image_type, file_size_bytes, captured_at
                ) VALUES (
                    'test_no_constraint', 123456, 'test_user', 'Test User',
                    'test_data', 'png', 'test', 100, NOW()
                );
            """))
            
            print("✅ Insert with invalid claim_id succeeded!")
            
            # Clean up test record
            await conn.execute(text("DELETE FROM images WHERE meeting_id = 'test_no_constraint';"))
            print("✅ Test record cleaned up")
            
            # Test insert with NULL claim_id (should also work)
            print("Testing insert with NULL claim_id...")
            
            await conn.execute(text("""
                INSERT INTO images (
                    meeting_id, claim_id, user_id, user_name, 
                    image_data, image_format, image_type, file_size_bytes, captured_at
                ) VALUES (
                    'test_null_claim', NULL, 'test_user', 'Test User',
                    'test_data', 'png', 'test', 100, NOW()
                );
            """))
            
            print("✅ Insert with NULL claim_id succeeded!")
            
            # Clean up test record
            await conn.execute(text("DELETE FROM images WHERE meeting_id = 'test_null_claim';"))
            print("✅ Test record cleaned up")
            
            print("✅ No constraint testing completed successfully!")
            
    except Exception as e:
        print(f"❌ No constraint testing failed: {e}")
        raise

if __name__ == "__main__":
    print("🚀 Removing claim_id foreign key constraint")
    print("=" * 50)
    
    # Run the removal
    asyncio.run(remove_claim_id_constraint())
    
    # Test without constraint
    asyncio.run(test_no_constraint())
    
    print("\n" + "=" * 50)
    print("🎉 All done! The claim_id constraint has been removed.")
    print("💡 You can now use any claim_id value without validation.")
