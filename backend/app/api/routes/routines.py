from typing import Annotated
from uuid import UUID

from app.api.deps import get_current_user
from app.db.models import User
from app.db.session import get_session
from app.schemas.routines import (
    RoutineCreate,
    RoutineExerciseCreate,
    RoutineExerciseRead,
    RoutineRead,
    RoutineUpdate,
)
from app.services import routines as routine_service
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

current_user = Annotated[User, Depends(get_current_user)]
db_session = Annotated[AsyncSession, Depends(get_session)]

router = APIRouter(prefix="/routines", tags=["Routines"])


@router.post("", response_model=RoutineRead, status_code=status.HTTP_201_CREATED)
async def create_routine(session: db_session, user: current_user, data: RoutineCreate):
    return await routine_service.create_routine(session, user, data)


@router.get("", response_model=list[RoutineRead], status_code=status.HTTP_200_OK)
async def list_routines(session: db_session, user: current_user):
    return await routine_service.list_routines(session, user)


@router.get("/{routine_id}", response_model=RoutineRead, status_code=status.HTTP_200_OK)
async def get_routine(routine_id: UUID, session: db_session, user: current_user):
    return await routine_service.get_routine(session, user, routine_id)


@router.patch(
    "/{routine_id}", response_model=RoutineRead, status_code=status.HTTP_200_OK
)
async def update_routine_name(
    routine_id: UUID,
    session: db_session,
    user: current_user,
    data: RoutineUpdate,
):
    return await routine_service.update_routine_name(session, data, user, routine_id)


@router.delete("/{routine_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_routine(routine_id: UUID, session: db_session, user: current_user):
    return await routine_service.delete_routine(session, user, routine_id)


@router.post(
    "/{routine_id}/exercises",
    response_model=RoutineExerciseRead,
    status_code=status.HTTP_201_CREATED,
)
async def add_exercise_to_routine(
    routine_id: UUID,
    session: db_session,
    user: current_user,
    data: RoutineExerciseCreate,
):
    return await routine_service.add_exercise_to_routine(
        session, user, routine_id, data
    )


@router.delete(
    "/{routine_id}/exercises/{routine_exercise_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def remove_exercise_from_routine(
    routine_id: UUID, routine_exercise_id: UUID, session: db_session, user: current_user
):
    return await routine_service.remove_exercise_from_routine(
        session, user, routine_id, routine_exercise_id
    )
