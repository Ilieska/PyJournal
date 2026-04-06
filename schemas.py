from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime


class JournalBase(BaseModel):
    journal: str = Field(min_length=1, max_length=5000)


class UserBase(BaseModel):
    user_name: str = Field(min_length=1, max_length=30)
    user_email: str = Field(min_length=1, max_length=255)


class JournalCreate(JournalBase):
    pass


class JournalUpdate(JournalBase):
    pass


class JournalRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # Enables ORM mode
    journal_id: int
    journal_timestamp: datetime
    journal: str
    user_id: int | None


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user_id: int
    user_email: str


class MessageResponse(BaseModel):
    message: str
