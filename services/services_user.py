import repositories.datafuncs_user as repo
from sqlalchemy.ext.asyncio import AsyncSession

import hashlib


async def add_user(db: AsyncSession, user_name: str, user_email: str, password: str):

    existing_user = await repo.get_user_by_email(db, user_email)

    if existing_user is not None:
        raise ValueError("User already exists")

    password_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
    return await repo.insert_user(db, user_name, user_email, password_hash)

import hashlib
import secrets

import repositories.datafuncs_user as repo
from models import User
from sqlalchemy.ext.asyncio import AsyncSession


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


async def add_user(
    db: AsyncSession, user_name: str, user_email: str, password: str
) -> User:
    existing_user = await repo.get_user_by_email(db, user_email)
    if existing_user is not None:
        raise ValueError("User email already exists")

    return await repo.insert_user(db, user_name, user_email, hash_password(password))


async def authenticate_user(
    db: AsyncSession, user_email: str, password: str
) -> User | None:
    user = await repo.get_user_by_email(db, user_email)
    if user is None:
        return None

    if not secrets.compare_digest(user.user_password_hash, hash_password(password)):
        return None

    return user