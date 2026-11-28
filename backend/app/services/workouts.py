from datetime import UTC, date, datetime
from uuid import UUID

from app.db.models import RoutineExercises, Routines, User, WorkoutExercises, Workouts
from app.schemas.routines import RoutineCreate
from app.schemas.workouts import (
    RoutineExerciseOrderRead,
    SaveWorkoutAsRoutineRead,
    WorkoutCreate,
    WorkoutFinish,
    WorkoutFinishRead,
)
from fastapi import HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession


async def create_workout(
    session: AsyncSession, user: User, data: WorkoutCreate
) -> Workouts:
    name = data.name
    routine_exercises = []

    if data.routine_id is not None:
        result = await session.execute(
            select(Routines).where(
                Routines.id == data.routine_id, Routines.user_id == user.id
            )
        )

        routine = result.scalar_one_or_none()

        if routine is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No routine found with that id",
            )

        if name is None:
            name = routine.name

        result = await session.execute(
            select(RoutineExercises)
            .where(RoutineExercises.routine_id == routine.id)
            .order_by(RoutineExercises.position)
        )
        routine_exercises = result.scalars().all()

    if name is None:
        name = date.today().isoformat()

    workout = Workouts(
        user_id=user.id,
        name=name,
        routine_id=data.routine_id,
    )

    session.add(workout)
    await session.flush()
    session.add_all(
        [
            WorkoutExercises(
                workout_id=workout.id,
                exercise_id=exercise.exercise_id,
                position=position,
            )
            for position, exercise in enumerate(routine_exercises, start=1)
        ]
    )
    await session.commit()
    await session.refresh(workout)
    return workout


async def list_workouts(session: AsyncSession, user: User) -> list[Workouts]:
    result = await session.execute(select(Workouts).where(Workouts.user_id == user.id))

    return list(result.scalars().all())


async def get_workout(session: AsyncSession, user: User, workout_id: UUID) -> Workouts:
    result = await session.execute(
        select(Workouts).where(Workouts.user_id == user.id, Workouts.id == workout_id)
    )

    workout = result.scalar_one_or_none()

    if workout is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No workout found with that id",
        )

    return workout


async def finish_workout(
    session: AsyncSession, user: User, workout_id: UUID, data: WorkoutFinish
) -> WorkoutFinishRead:
    workout = await get_workout(session, user, workout_id)

    if workout.ended_at is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A workout with this ID has already ended",
        )

    if data.save_order_to_routine:
        if workout.routine_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This workout has no routine to update",
            )

        routine_result = await session.execute(
            select(Routines.id).where(
                Routines.id == workout.routine_id,
                Routines.user_id == user.id,
            )
        )

        if routine_result.scalar_one_or_none() is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="The workout's routine was not found",
            )

        result = await session.execute(
            select(WorkoutExercises)
            .where(WorkoutExercises.workout_id == workout_id)
            .order_by(WorkoutExercises.position)
        )

        workout_exercises = result.scalars().all()

        await session.execute(
            delete(RoutineExercises).where(
                RoutineExercises.routine_id == workout.routine_id
            )
        )

        session.add_all(
            [
                RoutineExercises(
                    routine_id=workout.routine_id,
                    exercise_id=exercise.exercise_id,
                    position=position,
                )
                for position, exercise in enumerate(workout_exercises, start=1)
            ]
        )

    ended_at = datetime.now(UTC)
    workout.ended_at = ended_at
    await session.commit()
    return WorkoutFinishRead(
        id=workout.id,
        ended_at=ended_at,
        routine_order_saved=data.save_order_to_routine,
    )


async def save_workout_as_routine(
    session: AsyncSession, user: User, workout_id: UUID, data: RoutineCreate
) -> SaveWorkoutAsRoutineRead:
    workout = await get_workout(session, user, workout_id)

    if workout.ended_at is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Unable to save workout because it has not ended yet",
        )

    name_check = await session.execute(
        select(Routines.name).where(
            Routines.name == data.name,
            Routines.user_id == user.id,
        )
    )

    if name_check.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A routine with this name already exists",
        )

    routine = Routines(name=data.name, user_id=user.id)
    session.add(routine)
    try:
        await session.flush()

        result = await session.execute(
            select(WorkoutExercises)
            .where(WorkoutExercises.workout_id == workout.id)
            .order_by(WorkoutExercises.position)
        )
        workout_exercises = result.scalars().all()

        session.add_all(
            [
                RoutineExercises(
                    routine_id=routine.id,
                    exercise_id=exercise.exercise_id,
                    position=position,
                )
                for position, exercise in enumerate(workout_exercises, start=1)
            ]
        )
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A routine with this name already exists",
        )
    return SaveWorkoutAsRoutineRead(
        id=routine.id,
        name=routine.name,
        exercises=[
            RoutineExerciseOrderRead(
                exercise_id=exercise.exercise_id,
                position=position,
            )
            for position, exercise in enumerate(workout_exercises, start=1)
        ],
    )


async def delete_workout(session: AsyncSession, user: User, workout_id: UUID) -> None:
    workout = await get_workout(session, user, workout_id)

    await session.delete(workout)
    await session.commit()
