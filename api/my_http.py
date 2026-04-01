from fastapi import FastAPI, HTTPException
from models import JournalCreate, JournalUpdate
from repositories.data_connections import create_table_in_db
from contextlib import asynccontextmanager
from services.services_journal import (
    add_journal,
    delete_journal,
    id_journal_exists,
    print_journal,
    search_journal,
    update_journal,
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_table_in_db()  # will be executed before the application starts
    yield  # will be executed after the application has finished


app = FastAPI(lifespan=lifespan)

def get_journals(row): # changes SQLite rows into JSON-style dictionaries
    return {
        "id_journal": row[0],
        "datestamp": row[1],
        "journal": row[2],
    }

@app.get("/journals")
def get_journal():
    data = print_journal()
    results = []
    
    for row in data:
        results.append(get_journals(row))
    
    return results

@app.post("/journals/add")
def create_journal(journal: JournalCreate):
    add_journal(journal.journal)
    return {"message": "Created"}

@app.get("/journals/search")
def search_for_journal(text_to_search: str):
    results = search_journal(text_to_search)
    founded_data = []
    
    for row in results:
        founded_data.append(get_journals(row))
        
    return founded_data
    
@app.delete("/journals/delete/{journal_id}")
def erase_journal(journal_id: int):
    if not id_journal_exists(journal_id):
        raise HTTPException(status_code=404, detail="Journal not found")
    delete_journal(journal_id)
    return {"message": "Deleted"}

@app.put("/journals/update/{journal_id}")
def edit_journal(journal_id: int, journal: JournalUpdate):
    if not id_journal_exists(journal_id):
        raise HTTPException(status_code=404, detail="Journal not found")
    update_journal(journal_id, journal.journal)
    return {"message": "Updated"}
