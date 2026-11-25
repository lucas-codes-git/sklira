from typing import Annotated

from app.api.deps import get_current_user
from app.db.models import User
from app.db.session import get_session
from app.schemas.users import UserCreate, UserRead
from app.services.users import create_user
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register_user(
    session: Annotated[AsyncSession, Depends(get_session)], data: UserCreate
):
    created_user = await create_user(session, data)
    return created_user


@router.get("/me", response_model=UserRead)
async def get_me(current_user: Annotated[User, Depends(get_current_user)]):
    return current_user
