from pydantic import BaseModel, Field


class JournalCreate(BaseModel):
    journal: str | None = Field(default=None, min_length=1, strip_whitespace=True)


class JournalUpdate(BaseModel):
    journal: str | None = Field(default=None, min_length=1, strip_whitespace=True)


class JournalRead(BaseModel):
    id_journal: int
    datestamp: str
    journal: str


class MessageResponse(BaseModel):
    message: str
