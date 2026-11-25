from typing import Annotated

from app.core.security import create_access_token, verify_password
from app.db.session import get_session
from app.schemas.users import Token
from app.services.users import get_user_by_email
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(
    prefix="/auth",
    tags=["Auth"],
)


@router.post("/login", response_model=Token, status_code=status.HTTP_200_OK)
async def login(
    session: Annotated[AsyncSession, Depends(get_session)],
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
):
    user = await get_user_by_email(session, form_data.username)

    if user is None or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # this is technically not doing anthing now
    # in the future we will de-activate accounts based on last log-in times exceeding a threshold
    # costs nothing to leave this in, will act as a reminder to add sessions in v2
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive",
        )

    token = create_access_token(str(user.id))

    return Token(access_token=token, token_type="bearer")
