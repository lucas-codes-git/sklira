from typing import Annotated
from uuid import UUID

from app.api.deps import get_current_user
from app.db.models import User
from app.db.session import get_session
from app.schemas.exercises import ExerciseRead
from app.schemas.workout_exercises import (
    WorkoutExercisesAddExercise,
    WorkoutExercisesSwap,
)
from app.schemas.workouts import WorkoutExerciseOrderRead
from app.services import workout_exercises as workout_exercise_service
from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

current_user = Annotated[User, Depends(get_current_user)]
db_session = Annotated[AsyncSession, Depends(get_session)]

router = APIRouter(prefix="/workouts", tags=["Workout exercises"])


@router.post(
    "/{workout_id}/exercises",
    response_model=WorkoutExerciseOrderRead,
    status_code=status.HTTP_201_CREATED,
)
async def add_exercise_to_workout(
    workout_id: UUID,
    data: WorkoutExercisesAddExercise,
    session: db_session,
    user: current_user,
):
    workout_exercise = await workout_exercise_service.add_exercise_to_workout(
        session, workout_id, user, data
    )
    return WorkoutExerciseOrderRead(
        id=workout_exercise.id,
        exercise_id=workout_exercise.exercise_id,
        position=workout_exercise.position,
        exercise=ExerciseRead.model_validate(workout_exercise.exercise),
        sets=[],
    )


@router.post("/{workout_id}/exercises/swap", status_code=status.HTTP_204_NO_CONTENT)
async def swap_workout_exercises(
    workout_id: UUID,
    data: WorkoutExercisesSwap,
    session: db_session,
    user: current_user,
):
    await workout_exercise_service.swap_exercises(
        session, workout_id, user, data
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete(
    "/{workout_id}/exercises/{workout_exercise_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def remove_exercise_from_workout(
    workout_id: UUID,
    workout_exercise_id: UUID,
    session: db_session,
    user: current_user,
):
    await workout_exercise_service.remove_exercise_from_workout(
        session, workout_id, user, workout_exercise_id
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
