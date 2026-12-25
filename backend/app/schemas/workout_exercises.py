from uuid import UUID

from pydantic import BaseModel, Field, model_validator


class WorkoutExercisesAddExercise(BaseModel):
    exercise_id: UUID
    position: int = Field(ge=1)


class WorkoutExercisesSwap(BaseModel):
    from_position: int = Field(ge=1)
    to_position: int = Field(ge=1)

    @model_validator(mode="after")
    def positions_must_differ(self):
        if self.from_position == self.to_position:
            raise ValueError("from_position and to_position must be different")
        return self
