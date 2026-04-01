from pydantic import BaseModel



class JournalCreate(BaseModel):
    journal: str
    
class JournalUpdate(BaseModel):
    journal: str