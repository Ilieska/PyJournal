from sqlalchemy.ext.asyncio import (
    create_async_engine, 
    async_sessionmaker, 
    AsyncSession
    )
from typing import AsyncGenerator


DATABASE_URL = "postgresql+asyncpg://postgres:asdasd@localhost:5432/journals"


# Engine is a factory that can create new database connections,
# which also holds onto connections inside of a Connection Pool for fast reuse
engine = create_async_engine(DATABASE_URL, echo=True)


# a sessionmaker(), also in the same scope as the engine
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)



# we can now construct a SessionLocal() and include begin()/commit()/rollback()

async def get_db() -> AsyncGenerator[AsyncSession]:
    async with SessionLocal() as session:
        yield session
        