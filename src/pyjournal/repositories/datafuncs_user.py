from sqlalchemy import select

from ..db.data_connections import AsyncSession
from src.pyjournal.db.models import User


async def get_user_by_id(db: AsyncSession, user_id: int) -> User | None:
    return await db.get(User, user_id)


async def get_user_by_email(db: AsyncSession, user_email: str) -> User | None:
    result = await db.execute(select(User).where(User.user_email == user_email))
    return result.scalar_one_or_none()


async def insert_user(
    db: AsyncSession, user_name: str, user_email: str, user_password_hash: str
) -> User:

    user = User(
        user_name=user_name,
        user_email=user_email,
        user_password_hash=user_password_hash,
    )

    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user
