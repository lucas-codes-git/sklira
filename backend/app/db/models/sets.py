from datetime import UTC, datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from app.db.base import Base
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.db.models.workout_exercises import WorkoutExercises


class Sets(Base):
    __tablename__ = "sets"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    workout_exercise_id: Mapped[UUID] = mapped_column(
        Uuid, ForeignKey("workout_exercises.id", ondelete="CASCADE")
    )
    weight: Mapped[Decimal] = mapped_column(Numeric(6, 2))
    reps: Mapped[int] = mapped_column(Integer)
    rir: Mapped[int | None] = mapped_column(Integer, default=None)
    set_type: Mapped[str] = mapped_column(
        String(10), default="working", server_default="working"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )

    workout_exercise: Mapped["WorkoutExercises"] = relationship(back_populates="sets")

    __table_args__ = (
        CheckConstraint("weight >= 0", name="ck_sets_weight_zero_or_positive"),
        CheckConstraint("reps >= 0", name="ck_sets_reps_zero_or_positive"),
        CheckConstraint(
            "set_type IN ('warmup', 'working', 'failure')",
            name="ck_sets_set_type",
        ),
    )
