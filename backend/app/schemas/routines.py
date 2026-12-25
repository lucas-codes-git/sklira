from datetime import datetime
from uuid import UUID

from app.schemas.exercises import ExerciseRead
from pydantic import BaseModel, ConfigDict, Field, field_validator


class RoutineCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("name cannot be blank")
        return value


class RoutineUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("name cannot be blank")
        return value


class RoutineRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    created_at: datetime
    updated_at: datetime
    routine_exercises: list["RoutineExerciseRead"] = Field(default_factory=list)


class RoutineExerciseCreate(BaseModel):
    exercise_id: UUID
    position: int = Field(ge=1)


class RoutineExerciseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    routine_id: UUID
    exercise_id: UUID
    position: int
    created_at: datetime
    updated_at: datetime
    exercise: ExerciseRead
