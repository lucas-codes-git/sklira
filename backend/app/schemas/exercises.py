from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class MuscleGroupRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    name: str


class MuscleTargetWrite(BaseModel):
    muscle_group_id: UUID
    role: Literal["primary", "secondary"] = "primary"


class MuscleTargetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    muscle_group_id: UUID
    role: str
    muscle_group: MuscleGroupRead


class ExerciseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID | None
    name: str
    created_at: datetime
    updated_at: datetime
    muscle_targets: list[MuscleTargetRead] = Field(default_factory=list)


class ExerciseCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    muscle_targets: list[MuscleTargetWrite] = Field(default_factory=list)

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("name cannot be blank")
        return value

    @model_validator(mode="after")
    def muscle_groups_must_be_unique(self):
        muscle_group_ids = [
            target.muscle_group_id for target in self.muscle_targets
        ]
        if len(muscle_group_ids) != len(set(muscle_group_ids)):
            raise ValueError("Each muscle group can only be targeted once")
        return self


class ExerciseUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    muscle_targets: list[MuscleTargetWrite] | None = None

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("name cannot be blank")
        return value

    @model_validator(mode="after")
    def validate_changes(self):
        if not self.model_fields_set:
            raise ValueError("Provide at least one exercise field to update")
        if "name" in self.model_fields_set and self.name is None:
            raise ValueError("name cannot be null")
        if "muscle_targets" in self.model_fields_set and self.muscle_targets is None:
            raise ValueError("muscle_targets cannot be null; use an empty list to clear")
        if self.muscle_targets is not None:
            muscle_group_ids = [
                target.muscle_group_id for target in self.muscle_targets
            ]
            if len(muscle_group_ids) != len(set(muscle_group_ids)):
                raise ValueError("Each muscle group can only be targeted once")
        return self
