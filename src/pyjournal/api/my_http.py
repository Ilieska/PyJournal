from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Path, status
from fastapi.responses import JSONResponse
from fastapi.security import (
    OAuth2PasswordBearer,
    OAuth2PasswordRequestForm,
)
from src.pyjournal.core.exceptions import NotFound
from src.pyjournal.db.models import User
from src.pyjournal.schemas.journal import JournalCreate, JournalUpdate, JournalRead
from src.pyjournal.schemas.user import UserCreate, UserRead
from src.pyjournal.schemas.token import Token

from src.pyjournal.db.data_connections import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from src.pyjournal.services.services_journal import (
    add_journal,
    delete_journal,
    print_journal,
    search_journal,
    update_journal,
    get_journal_by_id,
)
from src.pyjournal.services.services_user import (
    add_user,
    authenticate_user,
    create_access_token,
    get_user_from_token,
)

app = FastAPI()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


async def get_current_user(
    token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)
) -> User:
    user = await get_user_from_token(db, token)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


@app.post("/auth/token", response_model=Token)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
):
    user = await authenticate_user(db, form_data.username, form_data.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(user)
    return {"access_token": access_token, "token_type": "bearer"}


@app.post(
    "/user/register", response_model=UserRead, status_code=status.HTTP_201_CREATED
)
async def register_user(user: UserCreate, db: AsyncSession = Depends(get_db)):

    try:
        return await add_user(db, user.user_name, user.user_email, user.password)

    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


# Journals #
JournalId = Annotated[
    int, Path(ge=1, le=2147483647)
]  # Prevent a huge number ID - bad input


@app.get("/journals/search", response_model=list[JournalRead])
async def search_for_journal(
    text_to_search: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await search_journal(db, text_to_search, current_user.user_id)


@app.get("/journals/{journal_id}", response_model=JournalRead)
async def get_one_journal(
    journal_id: JournalId,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    row = await get_journal_by_id(db, journal_id, current_user.user_id)

    if not row:
        raise HTTPException(status_code=404, detail="Journal not found")

    if row.user_id != current_user.user_id:
        raise HTTPException(status_code=403)

    return row


@app.get("/journals", response_model=list[JournalRead])
async def get_journals(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await print_journal(db, current_user.user_id)


@app.post("/journals", response_model=JournalRead, status_code=status.HTTP_201_CREATED)
async def create_journal(
    journal: JournalCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await add_journal(db, journal.journal, current_user.user_id)


@app.delete("/journals/{journal_id}", response_model=JournalRead)
async def erase_journal(
    journal_id: JournalId,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await delete_journal(db, journal_id, current_user.user_id)


@app.put("/journals/{journal_id}", response_model=JournalRead)
async def edit_journal(
    journal_id: JournalId,
    journal: JournalUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await update_journal(db, journal_id, journal.journal, current_user.user_id)


@app.exception_handler(NotFound)
async def not_found_handler(request, exc):
    return JSONResponse(status_code=404, content={"detail": str(exc)})
