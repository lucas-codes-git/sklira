from uuid import UUID

from app.db.models import Exercises, RoutineExercises, Routines, User
from app.schemas.routines import RoutineCreate, RoutineExerciseCreate, RoutineUpdate
from fastapi import HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession


async def create_routine(
    session: AsyncSession, user: User, data: RoutineCreate
) -> Routines:
    result = await session.execute(
        select(Routines.id).where(
            Routines.name == data.name,
            Routines.user_id == user.id,
        )
    )

    if result.first() is not None:
        raise HTTPException(
            detail="A routine with this name already exists",
            status_code=status.HTTP_409_CONFLICT,
        )

    routine = Routines(name=data.name, user_id=user.id)
    session.add(routine)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            detail="A routine with this name already exists",
            status_code=status.HTTP_409_CONFLICT,
        )
    await session.refresh(routine)
    return routine


async def list_routines(session: AsyncSession, user: User) -> list[Routines]:
    result = await session.execute(
        select(Routines).where(Routines.user_id == user.id).order_by(Routines.name)
    )

    return list(result.scalars().all())


async def get_routine(session: AsyncSession, user: User, routine_id: UUID) -> Routines:
    result = await session.execute(
        select(Routines).where(Routines.user_id == user.id, Routines.id == routine_id)
    )

    routine = result.scalar_one_or_none()

    if routine is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No routine found with that id",
        )

    return routine


async def update_routine_name(
    session: AsyncSession, data: RoutineUpdate, user: User, routine_id: UUID
):
    routine = await get_routine(session, user, routine_id)

    if data.name is None:
        return routine

    duplicate = await session.execute(
        select(Routines.id).where(
            Routines.user_id == user.id,
            Routines.name == data.name,
            Routines.id != routine_id,
        )
    )

    if duplicate.first() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A routine with this name already exists",
        )

    routine.name = data.name
    try:
        await session.commit()

    # race condition protection
    # for cases where 2 requests for a name change go in at the same time
    # user double clicks "save" or two tabs open at the same time, slow response retry
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A routine with this name already exists",
        )
    await session.refresh(routine)
    return routine


async def delete_routine(session: AsyncSession, user: User, routine_id: UUID) -> None:
    routine = get_routine(session, user, routine_id)

    await session.delete(routine)
    await session.commit()


async def add_exercise_to_routine(
    session: AsyncSession, user: User, routine_id: UUID, data: RoutineExerciseCreate
) -> RoutineExercises:
    await get_routine(session, user, routine_id)

    exercise = await session.execute(
        select(Exercises.id).where(
            Exercises.id == data.exercise_id,
            or_(Exercises.user_id.is_(None), Exercises.user_id == user.id),
        )
    )

    if exercise.first() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No exercise found with id: {data.exercise_id}",
        )

    routine_exercise = RoutineExercises(
        routine_id=routine_id,
        exercise_id=data.exercise_id,
        position=data.position,
    )

    session.add(routine_exercise)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Position {data.position} is already taken in this routine",
        )
    await session.refresh(routine_exercise)
    return routine_exercise


async def remove_exercise_from_routine(
    session: AsyncSession, user: User, routine_id: UUID, routine_exercise_id: UUID
) -> None:
    await get_routine(session, user, routine_id)

    result = await session.execute(
        select(RoutineExercises).where(
            RoutineExercises.id == routine_exercise_id,
            RoutineExercises.routine_id == routine_id,
        )
    )

    routine_exercise = result.scalar_one_or_none()

    if routine_exercise is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Could not find an exercise in this routine with that id",
        )

    await session.delete(routine_exercise)
    await session.commit()
