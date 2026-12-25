from typing import Annotated
from uuid import UUID

from app.api.deps import get_current_user
from app.db.models import User
from app.db.session import get_session
from app.schemas.sets import SetCreate, SetRead, SetUpdate
from app.services import sets as set_service
from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

current_user = Annotated[User, Depends(get_current_user)]
db_session = Annotated[AsyncSession, Depends(get_session)]

router = APIRouter(tags=["Sets"])


@router.post(
    "/workout-exercises/{workout_exercise_id}/sets",
    response_model=SetRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_set(
    workout_exercise_id: UUID,
    data: SetCreate,
    session: db_session,
    user: current_user,
):
    return await set_service.create_set(
        session, user, workout_exercise_id, data
    )


@router.patch("/sets/{set_id}", response_model=SetRead)
async def update_set(
    set_id: UUID,
    data: SetUpdate,
    session: db_session,
    user: current_user,
):
    return await set_service.update_set(session, user, set_id, data)


@router.delete("/sets/{set_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_set(
    set_id: UUID,
    session: db_session,
    user: current_user,
):
    await set_service.delete_set(session, user, set_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
