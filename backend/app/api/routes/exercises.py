from typing import Annotated

from app.api.deps import get_current_user
from app.db.models import User
from app.db.session import get_session
from app.schemas.exercises import ExerciseCreate, ExerciseRead
from app.services import exercises as exercise_service
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

current_user = Annotated[User, Depends(get_current_user)]
db_session = Annotated[AsyncSession, Depends(get_session)]

router = APIRouter(prefix="/exercises", tags=["Exercises"])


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
