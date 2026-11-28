from typing import Annotated
from uuid import UUID

from app.api.deps import get_current_user
from app.db.models import User
from app.db.session import get_session
from app.schemas.routines import RoutineCreate
from app.schemas.workouts import (
    SaveWorkoutAsRoutineRead,
    WorkoutCreate,
    WorkoutFinish,
    WorkoutFinishRead,
    WorkoutRead,
)
from app.services import workouts as workout_services
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

current_user = Annotated[User, Depends(get_current_user)]
db_session = Annotated[AsyncSession, Depends(get_session)]

router = APIRouter(prefix="/workouts", tags=["Workouts"])


@router.post("", response_model=WorkoutRead, status_code=status.HTTP_201_CREATED)
async def create_workout(session: db_session, user: current_user, data: WorkoutCreate):
    return await workout_services.create_workout(session, user, data)


@router.get("", response_model=list[WorkoutRead], status_code=status.HTTP_200_OK)
async def list_workouts(session: db_session, user: current_user):
    return await workout_services.list_workouts(session, user)


@router.get("/{workout_id}", response_model=WorkoutRead, status_code=status.HTTP_200_OK)
async def get_workout(session: db_session, user: current_user, workout_id: UUID):
    return await workout_services.get_workout(session, user, workout_id)


@router.post(
    "/{workout_id}/finish",
    response_model=WorkoutFinishRead,
    status_code=status.HTTP_200_OK,
)
async def finish_workout(
    session: db_session, user: current_user, workout_id: UUID, data: WorkoutFinish
):
    return await workout_services.finish_workout(session, user, workout_id, data)


@router.post(
    "/{workout_id}/save-as-routine",
    response_model=SaveWorkoutAsRoutineRead,
    status_code=status.HTTP_201_CREATED,
)
async def save_workout_as_routine(
    session: db_session, user: current_user, workout_id: UUID, data: RoutineCreate
):
    return await workout_services.save_workout_as_routine(
        session, user, workout_id, data
    )


@router.delete("/{workout_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_workout(session: db_session, user: current_user, workout_id: UUID):
    return await workout_services.delete_workout(session, user, workout_id)
