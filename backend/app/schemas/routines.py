from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class RoutineCreate(BaseModel):
    name: str


class RoutineUpdate(BaseModel):
    name: str | None = None


class RoutineRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str


class RoutineExerciseCreate(BaseModel):
    exercise_id: UUID
    position: int = Field(ge=1)


class RoutineExerciseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    routine_id: UUID
    exercise_id: UUID
    position: int
