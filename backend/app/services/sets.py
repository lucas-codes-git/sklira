from datetime import UTC, datetime
from uuid import UUID

from app.db.models import Sets, User, WorkoutExercises
from app.schemas.sets import SetCreate, SetUpdate
from app.services.workouts import get_workout
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


async def get_set_for_user(
    session: AsyncSession, user: User, set_id: UUID
) -> tuple[Sets, WorkoutExercises]:
    workout_set = await session.scalar(
        select(Sets)
        .join(WorkoutExercises)
        .where(Sets.id == set_id)
    )
    if workout_set is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Set not found",
        )

    workout_exercise = await session.get(
        WorkoutExercises, workout_set.workout_exercise_id
    )
    if workout_exercise is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Set not found",
        )

    workout = await get_workout(session, user, workout_exercise.workout_id)
    if workout.ended_at is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Sets cannot be changed after a workout has ended",
        )
    return workout_set, workout_exercise


async def create_set(
    session: AsyncSession,
    user: User,
    workout_exercise_id: UUID,
    data: SetCreate,
) -> Sets:
    workout_exercise = await session.get(WorkoutExercises, workout_exercise_id)
    if workout_exercise is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workout exercise not found",
        )

    workout = await get_workout(session, user, workout_exercise.workout_id)
    if workout.ended_at is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Sets cannot be added after a workout has ended",
        )

    workout_set = Sets(
        workout_exercise_id=workout_exercise.id,
        weight=data.weight,
        reps=data.reps,
        rir=data.rir,
        set_type=data.set_type,
    )
    workout.updated_at = datetime.now(UTC)
    session.add(workout_set)
    await session.commit()
    await session.refresh(workout_set)
    return workout_set


async def update_set(
    session: AsyncSession,
    user: User,
    set_id: UUID,
    data: SetUpdate,
) -> Sets:
    workout_set, workout_exercise = await get_set_for_user(
        session, user, set_id
    )

    if "weight" in data.model_fields_set and data.weight is not None:
        workout_set.weight = data.weight
    if "reps" in data.model_fields_set and data.reps is not None:
        workout_set.reps = data.reps
    if "rir" in data.model_fields_set:
        workout_set.rir = data.rir
    if data.set_type is not None:
        workout_set.set_type = data.set_type

    workout = await get_workout(session, user, workout_exercise.workout_id)
    updated_at = datetime.now(UTC)
    workout_set.updated_at = updated_at
    workout.updated_at = updated_at
    await session.commit()
    await session.refresh(workout_set)
    return workout_set


async def delete_set(
    session: AsyncSession, user: User, set_id: UUID
) -> None:
    workout_set, workout_exercise = await get_set_for_user(
        session, user, set_id
    )
    workout = await get_workout(session, user, workout_exercise.workout_id)
    workout.updated_at = datetime.now(UTC)
    await session.delete(workout_set)
    await session.commit()
