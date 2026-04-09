from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    user_name: str = Field(min_length=1, max_length=30)
    user_email: EmailStr


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user_id: int
    user_name: str
    user_email: EmailStr


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=255)




class MessageResponse(BaseModel):
    message: str
