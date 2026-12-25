from datetime import UTC, datetime
from uuid import UUID

from app.db.models import (
    ExerciseMuscleGroups,
    Exercises,
    RoutineExercises,
    Routines,
    User,
)
from app.schemas.routines import RoutineCreate, RoutineExerciseCreate, RoutineUpdate
from fastapi import HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload


async def get_exercise_for_user(
    session: AsyncSession, user: User, exercise_id: UUID
) -> Exercises:
    exercise = await session.scalar(
        select(Exercises)
        .options(
            selectinload(Exercises.muscle_targets).selectinload(
                ExerciseMuscleGroups.muscle_group
            )
        )
        .where(
            Exercises.id == exercise_id,
            or_(Exercises.user_id.is_(None), Exercises.user_id == user.id),
        )
    )
    if exercise is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exercise not found",
        )
    return exercise


async def create_routine(
    session: AsyncSession, user: User, data: RoutineCreate
) -> Routines:
    routine = Routines(name=data.name, user_id=user.id)
    session.add(routine)
    try:
        await session.commit()
    except IntegrityError as error:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A routine with this name already exists",
        ) from error
    return await get_routine(session, user, routine.id)


async def list_routines(session: AsyncSession, user: User) -> list[Routines]:
    result = await session.scalars(
        select(Routines)
        .options(
            selectinload(Routines.routine_exercises).selectinload(
                RoutineExercises.exercise
            ).selectinload(Exercises.muscle_targets).selectinload(
                ExerciseMuscleGroups.muscle_group
            )
        )
        .where(Routines.user_id == user.id)
        .order_by(Routines.name)
    )
    return list(result)


async def get_routine(
    session: AsyncSession, user: User, routine_id: UUID
) -> Routines:
    routine = await session.scalar(
        select(Routines)
        .options(
            selectinload(Routines.routine_exercises).selectinload(
                RoutineExercises.exercise
            ).selectinload(Exercises.muscle_targets).selectinload(
                ExerciseMuscleGroups.muscle_group
            )
        )
        .where(Routines.user_id == user.id, Routines.id == routine_id)
    )
    if routine is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Routine not found",
        )
    return routine


async def update_routine_name(
    session: AsyncSession, data: RoutineUpdate, user: User, routine_id: UUID
) -> Routines:
    routine = await get_routine(session, user, routine_id)
    if data.name is None:
        return routine

    routine.name = data.name
    routine.updated_at = datetime.now(UTC)
    try:
        await session.commit()
    except IntegrityError as error:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A routine with this name already exists",
        ) from error
    await session.refresh(routine)
    return routine


async def delete_routine(
    session: AsyncSession, user: User, routine_id: UUID
) -> None:
    routine = await get_routine(session, user, routine_id)
    await session.delete(routine)
    await session.commit()


async def add_exercise_to_routine(
    session: AsyncSession,
    user: User,
    routine_id: UUID,
    data: RoutineExerciseCreate,
) -> RoutineExercises:
    routine = await get_routine(session, user, routine_id)
    exercise = await get_exercise_for_user(session, user, data.exercise_id)

    routine_exercise = RoutineExercises(
        routine_id=routine.id,
        exercise_id=data.exercise_id,
        position=data.position,
        exercise=exercise,
    )
    session.add(routine_exercise)
    routine.updated_at = datetime.now(UTC)

    try:
        await session.commit()
    except IntegrityError as error:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Position {data.position} is already taken in this routine",
        ) from error

    await session.refresh(routine_exercise)
    return routine_exercise


async def remove_exercise_from_routine(
    session: AsyncSession,
    user: User,
    routine_id: UUID,
    routine_exercise_id: UUID,
) -> None:
    routine = await get_routine(session, user, routine_id)
    routine_exercise = await session.scalar(
        select(RoutineExercises).where(
            RoutineExercises.id == routine_exercise_id,
            RoutineExercises.routine_id == routine.id,
        )
    )
    if routine_exercise is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exercise was not found in this routine",
        )

    routine.updated_at = datetime.now(UTC)
    await session.delete(routine_exercise)
    await session.commit()
