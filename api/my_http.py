from fastapi import FastAPI, HTTPException, status
from models import JournalCreate, JournalUpdate, JournalRead
from repositories.data_connections import create_table_in_db
from contextlib import asynccontextmanager
from services.services_journal import (
    add_journal,
    delete_journal,
    id_journal_exists,
    print_journal,
    search_journal,
    update_journal,
    get_journal_by_id,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_table_in_db()  # will be executed before the application starts
    yield  # will be executed after the application has finished


app = FastAPI(lifespan=lifespan)


def get_journal_row(
    row,
) -> JournalRead:  # changes SQLite rows into JSON-style dictionaries
    data = JournalRead(
        id_journal=row[0],
        datestamp=row[1],
        journal=row[2],
    )
    return data


@app.get("/journals/search", response_model=list[JournalRead])
def search_for_journal(text_to_search: str):

    results = search_journal(text_to_search)
    found_data = []

    for row in results:
        found_data.append(get_journal_row(row))

    return found_data


@app.get("/journals/{journal_id}", response_model=JournalRead)
def get_one_journal(journal_id: int):
    row = get_journal_by_id(journal_id)

    if not row:
        raise HTTPException(status_code=404, detail="Journal not found")

    return get_journal_row(row)


@app.get("/journals", response_model=list[JournalRead])
def get_journals():
    data = print_journal()
    results = []

    for row in data:
        results.append(get_journal_row(row))

    return results


@app.post("/journals", status_code=status.HTTP_201_CREATED)
def create_journal(journal: JournalCreate):
    add_journal(journal.journal)
    return {"message": "Created"}


@app.delete("/journals/{journal_id}")
def erase_journal(journal_id: int):
    if not id_journal_exists(journal_id):
        raise HTTPException(status_code=404, detail="Journal not found")
    delete_journal(journal_id)
    return {"message": "Deleted"}


@app.put("/journals/{journal_id}")
def edit_journal(journal_id: int, journal: JournalUpdate):
    if not id_journal_exists(journal_id):
        raise HTTPException(status_code=404, detail="Journal not found")
    update_journal(journal_id, journal.journal)
    return {"message": "Updated"}
