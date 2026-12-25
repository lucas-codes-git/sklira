from datetime import UTC, datetime
from uuid import UUID

from app.db.models import User, WorkoutExercises
from app.schemas.workout_exercises import (
    WorkoutExercisesAddExercise,
    WorkoutExercisesSwap,
)
from app.services.workouts import get_available_exercise, get_workout
from fastapi import HTTPException, status
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession


def require_active_workout(ended_at: datetime | None) -> None:
    if ended_at is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Exercises cannot be changed after a workout has ended",
        )


async def add_exercise_to_workout(
    session: AsyncSession,
    workout_id: UUID,
    user: User,
    data: WorkoutExercisesAddExercise,
) -> WorkoutExercises:
    workout = await get_workout(session, user, workout_id)
    require_active_workout(workout.ended_at)
    exercise = await get_available_exercise(session, user, data.exercise_id)

    workout_exercise = WorkoutExercises(
        workout_id=workout.id,
        exercise_id=data.exercise_id,
        position=data.position,
        exercise=exercise,
    )
    workout.updated_at = datetime.now(UTC)
    session.add(workout_exercise)
    try:
        await session.commit()
    except IntegrityError as error:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Position {data.position} is already taken in this workout",
        ) from error

    await session.refresh(workout_exercise)
    return workout_exercise


async def swap_exercises(
    session: AsyncSession,
    workout_id: UUID,
    user: User,
    data: WorkoutExercisesSwap,
) -> None:
    workout = await get_workout(session, user, workout_id)
    require_active_workout(workout.ended_at)

    result = await session.scalars(
        select(WorkoutExercises).where(
            WorkoutExercises.workout_id == workout.id,
            WorkoutExercises.position.in_(
                [data.from_position, data.to_position]
            ),
        )
    )
    exercises_by_position = {item.position: item for item in result}
    if (
        data.from_position not in exercises_by_position
        or data.to_position not in exercises_by_position
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Both exercise positions must exist in this workout",
        )

    from_exercise = exercises_by_position[data.from_position]
    to_exercise = exercises_by_position[data.to_position]
    from_exercise.position, to_exercise.position = (
        to_exercise.position,
        from_exercise.position,
    )
    workout.updated_at = datetime.now(UTC)
    await session.execute(
        text("SET CONSTRAINTS uq_workout_exercises_position DEFERRED")
    )
    await session.commit()


async def remove_exercise_from_workout(
    session: AsyncSession,
    workout_id: UUID,
    user: User,
    workout_exercise_id: UUID,
) -> None:
    workout = await get_workout(session, user, workout_id)
    require_active_workout(workout.ended_at)

    workout_exercise = await session.scalar(
        select(WorkoutExercises).where(
            WorkoutExercises.id == workout_exercise_id,
            WorkoutExercises.workout_id == workout.id,
        )
    )
    if workout_exercise is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exercise was not found in this workout",
        )

    workout.updated_at = datetime.now(UTC)
    await session.delete(workout_exercise)
    await session.commit()
