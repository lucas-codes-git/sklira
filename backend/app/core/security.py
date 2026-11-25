from datetime import UTC, datetime, timedelta

import jwt
from app.core.config import settings
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    hashed_password = password_hash.hash(password)
    return hashed_password


def verify_password(plain_password: str, hashed_password: str) -> bool:
    verified_password = password_hash.verify(
        password=plain_password, hash=hashed_password
    )
    return verified_password


def create_access_token(subject: str):
    expire = datetime.now(UTC) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub": subject,
        "exp": expire,
    }
    token = jwt.encode(
        payload=payload,
        key=settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )

    return token


def decode_token(token: str):
    decoded_token = jwt.decode(
        token,
        key=settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM],
    )

    return decoded_token
