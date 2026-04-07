from datetime import UTC, datetime, timedelta

from models import User
import repositories.datafuncs_user as repo
from sqlalchemy.ext.asyncio import AsyncSession

from pwdlib import PasswordHash
import jwt
import os
from dotenv import load_dotenv


# Load variables from .env into the environment
load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY is not set. Add it to your .env file.")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


hasher = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return hasher.hash(password)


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

    if not hasher.verify(password, user.user_password_hash):
        return None

    return user


def create_access_token(user: User) -> str:
    expire = datetime.now(UTC) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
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
