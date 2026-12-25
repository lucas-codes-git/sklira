from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class SetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    workout_exercise_id: UUID
    weight: Decimal
    reps: int
    rir: int | None
    set_type: Literal["warmup", "working", "failure"]


class SetCreate(BaseModel):
    weight: Decimal = Field(gt=0, max_digits=6, decimal_places=2)
    reps: int = Field(gt=0)
    rir: int | None = Field(default=None, ge=0)
    set_type: Literal["warmup", "working", "failure"] = "working"


class SetUpdate(BaseModel):
    weight: Decimal | None = Field(default=None, gt=0, max_digits=6, decimal_places=2)
    reps: int | None = Field(default=None, gt=0)
    rir: int | None = Field(default=None, ge=0)
    set_type: Literal["warmup", "working", "failure"] | None = None

    @model_validator(mode="after")
    def validate_changes(self):
        if not self.model_fields_set:
            raise ValueError("Provide at least one set field to update")
        if "weight" in self.model_fields_set and self.weight is None:
            raise ValueError("weight cannot be null")
        if "reps" in self.model_fields_set and self.reps is None:
            raise ValueError("reps cannot be null")
        if "set_type" in self.model_fields_set and self.set_type is None:
            raise ValueError("set_type cannot be null")
        return self
