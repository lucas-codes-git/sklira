from datetime import UTC, datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from app.db.base import Base
from sqlalchemy import DateTime, ForeignKey, Integer, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.db.models.exercises import Exercises
    from app.db.models.routines import Routines


class RoutineExercises(Base):
    __tablename__ = "routine_exercises"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    routine_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("routines.id"))
    exercise_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("exercises.id"))
    position: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )

    routine: Mapped["Routines"] = relationship(back_populates="routine_exercises")
    exercise: Mapped["Exercises"] = relationship()
