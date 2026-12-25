from datetime import UTC, datetime
from uuid import UUID

from app.db.models import (
    ExerciseMuscleGroups,
    Exercises,
    MuscleGroups,
    User,
)
from app.schemas.exercises import (
    ExerciseCreate,
    ExerciseUpdate,
    MuscleTargetWrite,
)
from fastapi import HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload


def exercise_query():
    return select(Exercises).options(
        selectinload(Exercises.muscle_targets).selectinload(
            ExerciseMuscleGroups.muscle_group
        )
    )


async def list_muscle_groups(session: AsyncSession) -> list[MuscleGroups]:
    result = await session.scalars(
        select(MuscleGroups).order_by(MuscleGroups.name)
    )
    return list(result)


async def muscle_target_rows(
    session: AsyncSession, targets: list[MuscleTargetWrite]
) -> list[ExerciseMuscleGroups]:
    muscle_group_ids = {target.muscle_group_id for target in targets}
    if muscle_group_ids:
        found_ids = set(
            await session.scalars(
                select(MuscleGroups.id).where(
                    MuscleGroups.id.in_(muscle_group_ids)
                )
            )
        )
        if found_ids != muscle_group_ids:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Muscle group not found",
            )

    return [
        ExerciseMuscleGroups(
            muscle_group_id=target.muscle_group_id,
            role=target.role,
        )
        for target in targets
    ]


async def list_exercises(session: AsyncSession, user: User) -> list[Exercises]:
    result = await session.scalars(
        exercise_query()
        .where(or_(Exercises.user_id.is_(None), Exercises.user_id == user.id))
        .order_by(Exercises.name)
    )
    return list(result)


async def get_exercise(
    session: AsyncSession, user: User, exercise_id: UUID
) -> Exercises:
    exercise = await session.scalar(
        exercise_query().where(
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


async def create_exercise(
    session: AsyncSession, user: User, data: ExerciseCreate
) -> Exercises:
    result = await session.execute(
        select(Exercises.id).where(
            Exercises.name == data.name,
            or_(Exercises.user_id.is_(None), Exercises.user_id == user.id),
        )
    )
    if result.first() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An exercise with this name already exists",
        )

    exercise = Exercises(
        name=data.name,
        user_id=user.id,
        muscle_targets=await muscle_target_rows(session, data.muscle_targets),
    )
    session.add(exercise)
    try:
        await session.commit()
    except IntegrityError as error:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An exercise with this name already exists",
        ) from error
    return await get_exercise(session, user, exercise.id)


async def update_exercise(
    session: AsyncSession,
    user: User,
    exercise_id: UUID,
    data: ExerciseUpdate,
) -> Exercises:
    exercise = await get_exercise(session, user, exercise_id)
    if exercise.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exercise not found",
        )

    if data.name is not None:
        exercise.name = data.name
    if data.muscle_targets is not None:
        exercise.muscle_targets = await muscle_target_rows(
            session, data.muscle_targets
        )
    exercise.updated_at = datetime.now(UTC)

    try:
        await session.commit()
    except IntegrityError as error:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An exercise with this name already exists",
        ) from error

    return await get_exercise(session, user, exercise.id)


async def delete_exercise(session: AsyncSession, user: User, exercise_id: UUID) -> None:
    exercise = await session.scalar(
        select(Exercises).where(
            Exercises.id == exercise_id,
            Exercises.user_id == user.id,
        )
    )
    if exercise is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exercise not found",
        )

    await session.delete(exercise)
    try:
        await session.commit()
    except IntegrityError as error:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Exercise is used by a routine or workout",
        ) from error
