from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy import create_engine
from app.core.config import settings

# Create engine lazily to ensure config is loaded
_engine = None
_AsyncSessionLocal = None

def get_engine():
    global _engine
    if _engine is None:
        _engine = create_async_engine(settings.DATABASE_URL, echo=False, future=True)
    return _engine

def get_AsyncSessionLocal():
    global _AsyncSessionLocal
    if _AsyncSessionLocal is None:
        _AsyncSessionLocal = async_sessionmaker(get_engine(), expire_on_commit=False, class_=AsyncSession)
    return _AsyncSessionLocal

# For backward compatibility
engine = get_engine()



async def get_session() -> AsyncSession:
    async with get_AsyncSessionLocal()() as session:
        yield session
