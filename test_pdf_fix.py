import asyncio
from backend.app.services.pdf_generator import fetch_claim_data_from_db
from backend.app.db.session import get_session

async def test():
    async for session in get_session():
        try:
            # Test with a claim number that exists
            result = await fetch_claim_data_from_db(session, '988765677')
            print('SUCCESS: Function call works with 2 arguments')
            print(f'Claim found: {result["claim"].claim_number if result.get("claim") else "None"}')
        except Exception as e:
            print(f'ERROR: {e}')
        break

if __name__ == "__main__":
    asyncio.run(test())
