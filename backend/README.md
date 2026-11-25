# Sklira Backend

FastAPI + SQLAlchemy (async) + Pydantic API for a fitness tracker. Users and auth are built; workout logging is next.

## Status

Done:

- User model (`app/db/models/users.py`) with UUID id, unique email, hashed password, optional name, `is_active`, and UTC `created_at`.
- Async session setup and table creation on startup (`app/db/session.py`, `lifespan` in `app/main.py`).
- Password hashing with pwdlib and JWT access tokens with PyJWT (`app/core/security.py`).
- Schemas: `UserCreate` (email validated with `EmailStr`), `UserRead` (no password), `Token`.
- `POST /users`: register. Returns 201, or 409 if the email exists.
- `POST /auth/login`: OAuth2 form login (`username` is the email). Returns a bearer token, 401 on bad credentials, 403 if the account is inactive.
- `GET /users/me`: returns the logged-in user. `get_current_user` in `app/api/deps.py` validates the token and checks `is_active` on every request.

Deferred:

- Deactivating and reactivating accounts. The `is_active` check exists, but nothing sets the flag yet.
- Email confirmation (needs a mail provider).

## Running locally

Requirements: Python 3.13, [uv](https://docs.astral.sh/uv/), and a Postgres instance. The dev database runs in Docker on port 5433.

```bash
cd backend
uv sync
uv run python -m app.main   # serves on http://localhost:8080
```

Open http://localhost:8080/docs. To call protected routes, click Authorize and log in with your email and password.

## Configuration

Settings load from `backend/.env` (see `app/core/config.py`). The file is git-ignored. Required keys:

- `ENV`: `dev` or `prod`
- `DEV_DB_URL`: SQLAlchemy URL using the `postgresql+psycopg://` driver
- `JWT_SECRET_KEY`: long random string, never committed
- `JWT_ALGORITHM`: for example `HS256`
- `ACCESS_TOKEN_EXPIRE_MINUTES`: integer

## Before production

- Add Alembic migrations. `create_all` on startup doesn't alter existing tables.
- Add a production database URL and make the config read it when `ENV=prod`.
- Load `JWT_SECRET_KEY` from the environment or a secrets manager, not a file.
- Add tests for register, login, and the 401/403/409 paths.

## Planned resources

Not built yet, listed for reference:

- Sets
- Workouts
- Workout_exercises
- Workout_routine
- Exercises
- Routines
- Routine_exercises