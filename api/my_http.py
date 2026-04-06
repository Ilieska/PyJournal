from fastapi import Depends, FastAPI, HTTPException, status
from schemas import JournalCreate, JournalUpdate, JournalRead
from repositories.data_connections import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from services.services_journal import (
    add_journal,
    delete_journal,
    id_journal_exists,
    print_journal,
    search_journal,
    update_journal,
    get_journal_by_id,
)

app = FastAPI()

@app.get("/journals/search", response_model=list[JournalRead])
async def search_for_journal(text_to_search: str, db: AsyncSession = Depends(get_db)):
    return await search_journal(db, text_to_search)


@app.get("/journals/{journal_id}", response_model=JournalRead)
async def get_one_journal(journal_id: int, db: AsyncSession = Depends(get_db)):

    row = await get_journal_by_id(db, journal_id)

    if not row:
        raise HTTPException(status_code=404, detail="Journal not found")
    
    return row


@app.get("/journals", response_model=list[JournalRead])
async def get_journals(db: AsyncSession = Depends(get_db)):
    return await print_journal(db)


@app.post("/journals", status_code=status.HTTP_201_CREATED)
async def create_journal(journal: JournalCreate, db: AsyncSession = Depends(get_db)):
    return await add_journal(db, journal.journal)


@app.delete("/journals/{journal_id}")
async def erase_journal(journal_id: int, db: AsyncSession = Depends(get_db)):

    if not await id_journal_exists(db, journal_id):
        raise HTTPException(status_code=404, detail="Journal not found")

    return await delete_journal(db, journal_id)


@app.put("/journals/{journal_id}", response_model=JournalRead)
async def edit_journal(
    journal_id: int, journal: JournalUpdate, db: AsyncSession = Depends(get_db)
):

    if not await id_journal_exists(db, journal_id):
        raise HTTPException(status_code=404, detail="Journal not found")

    return await update_journal(db, journal_id, journal.journal)
