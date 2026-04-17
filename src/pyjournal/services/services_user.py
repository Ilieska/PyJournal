from datetime import datetime, timedelta
from sqlalchemy.exc import IntegrityError

from src.pyjournal.db.models import User
import src.pyjournal.repositories.user_repositories as repo
from sqlalchemy.ext.asyncio import AsyncSession

from pwdlib import PasswordHash
import jwt
from src.pyjournal.core.config import ACCESS_TOKEN_EXPIRE_MINUTES, ALGORITHM, SECRET_KEY


hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return hasher.hash(password)


async def add_user(
    db: AsyncSession, user_name: str, user_email: str, password: str
) -> User:

    try:
        return await repo.insert_user(db, user_name, user_email, hash_password(password))
    except IntegrityError:
        await db.rollback()
        raise ValueError("User email already exists")


async def authenticate_user(
    db: AsyncSession, user_email: str, password: str
) -> User | None:
    user = await repo.get_user_by_email(db, user_email)
    if user is None:
        return None

    if not hasher.verify(password, user.user_password_hash):
        return None

    return user


def create_access_token(user: User) -> str:
    expire = datetime.now() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode = {
        "sub": str(user.user_id),
        "email": user.user_email,
        "exp": expire,
    }
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


async def get_user_by_id(db: AsyncSession, user_id: int) -> User | None:
    return await repo.get_user_by_id(db, user_id)


async def get_user_from_token(db: AsyncSession, token: str) -> User | None:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:
        return None

    user_id = payload.get("sub")
    if user_id is None:
        return None

    try:
        parsed_user_id = int(user_id)
    except (TypeError, ValueError):
        return None

    return await get_user_by_id(db, parsed_user_id)
