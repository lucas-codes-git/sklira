from uuid import UUID

from pydantic import BaseModel, ConfigDict


class RoutineCreate(BaseModel):
    name: str


class RoutineUpdate(BaseModel):
    name: str | None = None


class RoutineRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
