from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class WorkoutRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    routine_id: UUID | None
    started_at: datetime
    ended_at: datetime | None


class WorkoutCreate(BaseModel):
    name: str | None = None
    routine_id: UUID | None = None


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
    id: UUID
    name: str
    exercises: list[RoutineExerciseOrderRead]
