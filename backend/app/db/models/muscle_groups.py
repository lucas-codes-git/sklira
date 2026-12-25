from uuid import UUID, uuid4

from app.db.base import Base
from app.db.models.exercises import Exercises
from sqlalchemy import CheckConstraint, ForeignKey, Index, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship


class MuscleGroups(Base):
    __tablename__ = "muscle_groups"
    __table_args__ = (Index("uq_muscle_groups_slug", "slug", unique=True),)

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    slug: Mapped[str] = mapped_column(String(50))
    name: Mapped[str] = mapped_column(String(100))

    exercise_targets: Mapped[list["ExerciseMuscleGroups"]] = relationship(
        back_populates="muscle_group",
        cascade="all, delete-orphan",
    )


class ExerciseMuscleGroups(Base):
    __tablename__ = "exercise_muscle_groups"
    __table_args__ = (
        CheckConstraint(
            "role IN ('primary', 'secondary')",
            name="ck_exercise_muscle_groups_role",
        ),
        Index(
            "uq_exercise_muscle_groups_exercise_muscle",
            "exercise_id",
            "muscle_group_id",
            unique=True,
        ),
        Index("ix_exercise_muscle_groups_muscle_group_id", "muscle_group_id"),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    exercise_id: Mapped[UUID] = mapped_column(
        Uuid, ForeignKey("exercises.id", ondelete="CASCADE")
    )
    muscle_group_id: Mapped[UUID] = mapped_column(
        Uuid, ForeignKey("muscle_groups.id", ondelete="CASCADE")
    )
    role: Mapped[str] = mapped_column(String(20), default="primary")

    exercise: Mapped[Exercises] = relationship(back_populates="muscle_targets")
    muscle_group: Mapped[MuscleGroups] = relationship(
        back_populates="exercise_targets"
    )
