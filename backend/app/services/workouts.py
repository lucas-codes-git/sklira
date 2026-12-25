from datetime import UTC, date, datetime
from uuid import UUID

from app.db.models import (
    ExerciseMuscleGroups,
    Exercises,
    RoutineExercises,
    Routines,
    User,
    WorkoutExercises,
    Workouts,
)
from app.schemas.routines import RoutineCreate
from app.schemas.workouts import (
    RoutineExerciseOrderRead,
    SaveWorkoutAsRoutineRead,
    WorkoutCreate,
    WorkoutFinish,
    WorkoutFinishRead,
)
from fastapi import HTTPException, status
from sqlalchemy import delete, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload


def workout_query():
    return select(Workouts).options(
        selectinload(Workouts.workout_exercises).selectinload(
            WorkoutExercises.sets
        ),
        selectinload(Workouts.workout_exercises).selectinload(
            WorkoutExercises.exercise
        ).selectinload(Exercises.muscle_targets).selectinload(
            ExerciseMuscleGroups.muscle_group
        ),
    )


async def create_workout(
    session: AsyncSession, user: User, data: WorkoutCreate
) -> Workouts:
    routine = None
    routine_exercises: list[RoutineExercises] = []

    if data.routine_id is not None:
        routine = await session.scalar(
            select(Routines)
            .options(
                selectinload(Routines.routine_exercises).selectinload(
                    RoutineExercises.exercise
                ).selectinload(Exercises.muscle_targets).selectinload(
                    ExerciseMuscleGroups.muscle_group
                )
            )
            .where(Routines.id == data.routine_id, Routines.user_id == user.id)
        )
        if routine is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Routine not found",
            )
        routine_exercises = routine.routine_exercises

    workout = Workouts(
        user_id=user.id,
        name=data.name
        or (routine.name if routine is not None else date.today().isoformat()),
        routine_id=routine.id if routine is not None else None,
    )
    session.add(workout)
    await session.flush()

    session.add_all(
        [
            WorkoutExercises(
                workout_id=workout.id,
                exercise_id=item.exercise_id,
                position=item.position,
            )
            for item in routine_exercises
        ]
    )
    await session.commit()
    return await get_workout(session, user, workout.id)


async def list_workouts(session: AsyncSession, user: User) -> list[Workouts]:
    result = await session.scalars(
        workout_query()
        .where(Workouts.user_id == user.id)
        .order_by(Workouts.started_at.desc())
    )
    return list(result)


async def get_workout(
    session: AsyncSession, user: User, workout_id: UUID
) -> Workouts:
    workout = await session.scalar(
        workout_query().where(
            Workouts.user_id == user.id,
            Workouts.id == workout_id,
        )
    )
    if workout is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workout not found",
        )
    return workout


async def finish_workout(
    session: AsyncSession,
    user: User,
    workout_id: UUID,
    data: WorkoutFinish,
) -> WorkoutFinishRead:
    workout = await get_workout(session, user, workout_id)
    if workout.ended_at is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This workout has already ended",
        )

    routine_order_saved = False
    if data.save_order_to_routine:
        if workout.routine_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This workout was not started from a routine",
            )

        routine = await session.scalar(
            select(Routines).where(
                Routines.id == workout.routine_id,
                Routines.user_id == user.id,
            )
        )
        if routine is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="The workout's routine was not found",
            )

        ordered_exercises = await session.scalars(
            select(WorkoutExercises)
            .where(WorkoutExercises.workout_id == workout.id)
            .order_by(WorkoutExercises.position)
        )
        await session.execute(
            delete(RoutineExercises).where(
                RoutineExercises.routine_id == routine.id
            )
        )
        session.add_all(
            [
                RoutineExercises(
                    routine_id=routine.id,
                    exercise_id=item.exercise_id,
                    position=position,
                )
                for position, item in enumerate(ordered_exercises, start=1)
            ]
        )
        routine.updated_at = datetime.now(UTC)
        routine_order_saved = True

    ended_at = datetime.now(UTC)
    workout.ended_at = ended_at
    workout.updated_at = ended_at
    await session.commit()
    return WorkoutFinishRead(
        id=workout.id,
        ended_at=ended_at,
        routine_order_saved=routine_order_saved,
    )


async def save_workout_as_routine(
    session: AsyncSession,
    user: User,
    workout_id: UUID,
    data: RoutineCreate,
) -> SaveWorkoutAsRoutineRead:
    workout = await get_workout(session, user, workout_id)
    if workout.ended_at is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Finish the workout before saving it as a routine",
        )

    routine = Routines(name=data.name, user_id=user.id)
    session.add(routine)
    try:
        await session.flush()
    except IntegrityError as error:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A routine with this name already exists",
        ) from error

    routine_exercises = [
        RoutineExercises(
            routine_id=routine.id,
            exercise_id=item.exercise_id,
            position=position,
        )
        for position, item in enumerate(
            sorted(workout.workout_exercises, key=lambda exercise: exercise.position),
            start=1,
        )
    ]
    session.add_all(routine_exercises)
    try:
        await session.commit()
    except IntegrityError as error:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A routine with this name already exists",
        ) from error

    await session.refresh(routine)
    return SaveWorkoutAsRoutineRead(
        id=routine.id,
        name=routine.name,
        routine_exercises=[
            RoutineExerciseOrderRead(
                exercise_id=item.exercise_id,
                position=item.position,
            )
            for item in routine_exercises
        ],
    )


async def delete_workout(
    session: AsyncSession, user: User, workout_id: UUID
) -> None:
    workout = await get_workout(session, user, workout_id)
    await session.delete(workout)
    await session.commit()


async def get_available_exercise(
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
