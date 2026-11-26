from uuid import UUID

from app.db.models import Routines, User
from app.schemas.routines import RoutineCreate, RoutineUpdate
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

# Reusable templates. A routine is never changed by a workout.
#
#| Method | Path | Purpose |
#|---|---|---|
#| POST | `/routines` | Create a routine |
#| GET | `/routines` | List your routines |
#| GET | `/routines/{routine_id}` | One routine, with its exercises in order |
#| PATCH | `/routines/{routine_id}` | Rename |
#| DELETE | `/routines/{routine_id}` | Delete |
#| POST | `/routines/{routine_id}/exercises` | Add an exercise at a position |
#| PATCH | `/routines/{routine_id}/exercises/{routine_exercise_id}` | Change an exercise's position |
#| DELETE | `/routines/{routine_id}/exercises/{routine_exercise_id}` | Remove an exercise |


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
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A routine with this name already exists",
        )
    await session.refresh(routine)
    return routine
