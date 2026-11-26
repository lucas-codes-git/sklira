from app.db.models import Exercises, User
from app.schemas.exercises import ExerciseCreate
from fastapi import HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession


async def list_exercises(session: AsyncSession, user: User) -> list[Exercises]:
    result = await session.execute(
        select(Exercises)
        .where(or_(Exercises.user_id.is_(None), Exercises.user_id == user.id))
        .order_by(Exercises.name)
    )
    return list(result.scalars().all())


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

    exercise = Exercises(name=data.name, user_id=user.id)
    session.add(exercise)
    await session.commit()
    await session.refresh(exercise)
    return exercise
