from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
import os

# Allow tests to override database engine via environment variable
if os.getenv("USE_TEST_DB") == "1" or os.getenv("TESTING") == "1":
    TEST_DB_URL = os.getenv("TEST_DB_URL", "sqlite+aiosqlite:///:memory:")
    engine = create_async_engine(TEST_DB_URL, echo=False)
else:
    engine = create_async_engine(settings.DATABASE_URL)

AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session