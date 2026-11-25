from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr


class UserCreate(BaseModel):
    email: EmailStr
    plain_password: str
    name: str | None = None


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    email: str  # this can stay as a string since it reads from the database which is pre validated
    name: str | None = None


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
