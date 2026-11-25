from app.core.security import hash_password
from app.db.models import User
from app.schemas.users import UserCreate
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


async def create_user(session: AsyncSession, user_info: UserCreate) -> User:

    existing = await get_user_by_email(session, user_info.email)
    if existing:
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists",
        )

    hashed_password = hash_password(user_info.plain_password)

    new_user = User(
        email=user_info.email,
        password_hash=hashed_password,
        name=user_info.name,
    )

    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)
    return new_user


async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    stmt = select(User).where(User.email == email)
    result = await session.scalars(stmt)
    return result.first()
