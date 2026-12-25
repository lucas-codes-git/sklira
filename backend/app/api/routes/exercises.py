from typing import Annotated
from uuid import UUID

from app.api.deps import get_current_user
from app.db.models import User
from app.db.session import get_session
from app.schemas.exercises import (
    ExerciseCreate,
    ExerciseRead,
    ExerciseUpdate,
    MuscleGroupRead,
)
from app.services import exercises as exercise_service
from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

current_user = Annotated[User, Depends(get_current_user)]
db_session = Annotated[AsyncSession, Depends(get_session)]

router = APIRouter(prefix="/exercises", tags=["Exercises"])
muscle_groups_router = APIRouter(
    prefix="/muscle-groups",
    tags=["Muscle groups"],
    dependencies=[Depends(get_current_user)],
)


@muscle_groups_router.get("", response_model=list[MuscleGroupRead])
async def get_muscle_groups(session: db_session):
    return await exercise_service.list_muscle_groups(session)


@router.get("", response_model=list[ExerciseRead], status_code=status.HTTP_200_OK)
async def get_exercises(session: db_session, user: current_user):
    return await exercise_service.list_exercises(session, user)


@router.post("", response_model=ExerciseRead, status_code=status.HTTP_201_CREATED)
async def create_exercise(
    session: db_session,
    data: ExerciseCreate,
    user: current_user,
):
    return await exercise_service.create_exercise(session, user, data)


@router.get("/{exercise_id}", response_model=ExerciseRead)
async def get_exercise(exercise_id: UUID, session: db_session, user: current_user):
    return await exercise_service.get_exercise(session, user, exercise_id)


@router.patch("/{exercise_id}", response_model=ExerciseRead)
async def update_exercise(
    exercise_id: UUID,
    data: ExerciseUpdate,
    session: db_session,
    user: current_user,
):
    return await exercise_service.update_exercise(
        session, user, exercise_id, data
    )


@router.delete("/{exercise_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_exercise(exercise_id: UUID, session: db_session, user: current_user):
    await exercise_service.delete_exercise(session, user, exercise_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
