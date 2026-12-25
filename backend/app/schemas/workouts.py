from datetime import datetime
from decimal import Decimal
from uuid import UUID

from app.schemas.exercises import ExerciseRead
from pydantic import BaseModel, ConfigDict, Field, field_validator


class WorkoutSetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    weight: Decimal
    reps: int
    rir: int | None
    set_type: str
    created_at: datetime
    updated_at: datetime


class WorkoutExerciseOrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    exercise_id: UUID
    position: int
    exercise: ExerciseRead
    sets: list[WorkoutSetRead] = Field(default_factory=list)


class WorkoutRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    routine_id: UUID | None
    started_at: datetime
    ended_at: datetime | None
    created_at: datetime
    updated_at: datetime
    workout_exercises: list[WorkoutExerciseOrderRead] = Field(default_factory=list)


class WorkoutCreate(BaseModel):
    name: str | None = Field(default=None, max_length=100)
    routine_id: UUID | None = None

    @field_validator("name")
    @classmethod
    def blank_name_becomes_none(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            return None
        return value


class WorkoutFinish(BaseModel):
    save_order_to_routine: bool = False


class WorkoutFinishRead(BaseModel):
    id: UUID
    ended_at: datetime
    routine_order_saved: bool


class RoutineExerciseOrderRead(BaseModel):
    exercise_id: UUID
    position: int


class SaveWorkoutAsRoutineRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    routine_exercises: list[RoutineExerciseOrderRead]
