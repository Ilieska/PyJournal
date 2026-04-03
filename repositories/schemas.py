from pydantic import BaseModel, Field
import datetime

class JournalBase(BaseModel):
    journal: str = Field(min_length=1, max_length=5000)


class JournalCreate(JournalBase):
    pass


class JournalUpdate(JournalBase):
    pass


class JournalRead(BaseModel):
    id_journal: int
    datestamp: datetime
    journal: str


class MessageResponse(BaseModel):
    message: str
