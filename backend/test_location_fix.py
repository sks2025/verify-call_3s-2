#!/usr/bin/env python3
"""
Test script to verify the location data handling fix
"""
import asyncio
from app.services.pdf_generator import fetch_claim_data_from_db
from app.db.session import get_session

async def test_location_handling():
    """Test that location data is handled correctly for both dict and object types"""
    async for session in get_session():
        try:
            # Test with a claim that might exist
            result = await fetch_claim_data_from_db(session, 'TEST123')
            print('Success: No error occurred')
            location = result.get("location")
            if location:
                print(f'Location data type: {type(location)}')
                if isinstance(location, dict):
                    print(f'Location keys: {list(location.keys())}')
                else:
                    print(f'Location object attributes: {dir(location)}')
            else:
                print('No location data found')
        except ValueError as e:
            print(f'Expected error (claim not found): {e}')
        except Exception as e:
            print(f'Unexpected error: {e}')
        finally:
            await session.close()
            break

if __name__ == "__main__":
    asyncio.run(test_location_handling())
