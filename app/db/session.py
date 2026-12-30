from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import (AsyncSession, async_sessionmaker, create_async_engine,)
from app.core.config import get_settings

settings = get_settings()

# 1. Engine = manages the pool of open connections to PostgreSQL
engine = create_async_engine(
    settings.DATABASE_URL,
    pool_size=settings.DB_POOL_SIZE,        # Steady connections kept open
    max_overflow=settings.DB_MAX_OVERFLOW,  # Extra temporary connections for spikes
    pool_timeout=settings.DB_POOL_TIMEOUT,  # Seconds to wait before TimeoutError
    pool_pre_ping=True,    # Runs quick "SELECT 1" check to avoid dead connection errors
    pool_recycle=1800,     # Replaces connections older than 30 mins
    echo=False,            # Set True temporarily if you want to print raw SQL in logs
)

# 2. Session factory = creates one isolated DB session per API request
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


# 3. Yield dependency = gives each FastAPI route a session, then returns it to pool
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session