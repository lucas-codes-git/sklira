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

## Database

The app stores six kinds of information. Users own their routines and workouts. Built-in exercises belong to no one and are visible to everyone.

How the tables connect:

- A **user** owns their **routines**, **workouts**, and any **exercises** they create.
- A **routine** is a reusable plan made of **exercises** in a set order.
- A **workout** is one training session. It may start from a routine, but it keeps its own copy of the exercises, so changing a routine later doesn't rewrite past workouts.
- A **workout exercise** is one exercise performed during a workout. It has **sets**, each recording the weight, reps, and effort.

Rules that apply everywhere:

- Positions (the order of exercises) start at 1 and can't repeat within a routine or workout. Two exercises can swap positions.
- Deleting a routine or workout also deletes its exercises and sets.
- An exercise can't be deleted while a routine or workout still uses it.
- Users can only see their own data. Requests for someone else's data return "not found."

### Users

Account holders. Owns everything else.

| Field | What it holds | Rules |
|---|---|---|
| `id` | Unique identifier | Created automatically |
| `email` | Login email | Must be unique. Up to 254 characters |
| `password_hash` | Scrambled password | The real password is never stored |
| `name` | Display name | Optional, up to 100 characters |
| `is_active` | Whether the account can log in | Defaults to on. Nothing turns it off yet |
| `created_at` | When the account was made | Set automatically |

### Exercises

The exercise catalog. Built-in exercises are shared by everyone. Users can add their own, visible only to them.

| Field | What it holds | Rules |
|---|---|---|
| `id` | Unique identifier | Created automatically |
| `user_id` | Who created it | Empty means built-in. Otherwise it's the creator |
| `name` | Exercise name | Up to 100 characters. Built-in names must be unique across the catalog. A user's own names must be unique among their exercises. |
| `created_at` / `updated_at` | When it was created and last changed | Set automatically |

### Routines

Reusable workout plans, such as "Push Day."

| Field | What it holds | Rules |
|---|---|---|
| `id` | Unique identifier | Created automatically |
| `user_id` | Owner | Required |
| `name` | Routine name | Up to 100 characters. Unique per user, so two users can each have "Push Day" |
| `created_at` / `updated_at` | When it was created and last changed | Set automatically |

### Routine exercises

The exercises in a routine, in order.

| Field | What it holds | Rules |
|---|---|---|
| `id` | Unique identifier | Created automatically |
| `routine_id` | Which routine | Required. Deleted with the routine |
| `exercise_id` | Which exercise | Required. Blocks deleting that exercise while it's used |
| `position` | Place in the order | Starts at 1. No two exercises in a routine can share a position |
| `created_at` / `updated_at` | When it was created and last changed | Set automatically |

### Workouts

One training session.

| Field | What it holds | Rules |
|---|---|---|
| `id` | Unique identifier | Created automatically |
| `user_id` | Owner | Required |
| `name` | Workout name, such as "Push Day" or "Mobility day" | Up to 100 characters. Required in the database. If left blank, it defaults to the routine's name, or today's date for a one-off |
| `routine_id` | Routine it started from | Optional. Cleared (not deleted) if the routine is deleted, so history is kept |
| `started_at` | When the session began | Set automatically when created |
| `ended_at` | When the session finished | Empty until finished. Can't be earlier than the start. Once set, the session's exercises can't be changed |
| `created_at` / `updated_at` | When it was created and last changed | Set automatically |

### Workout exercises

The exercises performed in one workout, in order.

| Field | What it holds | Rules |
|---|---|---|
| `id` | Unique identifier | Created automatically |
| `workout_id` | Which workout | Required. Deleted with the workout |
| `exercise_id` | Which exercise | Required. Blocks deleting that exercise while it's used |
| `position` | Place in the order | Starts at 1. No two exercises in a workout can share a position. Swapped with another exercise during the session, not changed in place |
| `created_at` / `updated_at` | When it was created and last changed | Set automatically |

### Sets

One set of an exercise: a single run of reps with a weight.

| Field | What it holds | Rules |
|---|---|---|
| `id` | Unique identifier | Created automatically |
| `workout_exercise_id` | Which exercise in the workout | Required. Deleted with it |
| `weight` | Weight lifted | Above 0. Up to 9,999.99. Unit not yet set |
| `reps` | Repetitions | Whole number above 0 |
| `rir` | Reps in reserve (how many more the lifter could have done) | Optional whole number. No limit set yet |
| `created_at` / `updated_at` | When it was logged and last changed | Set automatically |

## Planned API

Build in this order. Each step depends on the ones above it, so don't skip ahead. Every route except the exercise catalog is scoped to the logged-in user. Another user's IDs return 404.

1. **Exercise catalog:** list exercises, create your own, and delete one of yours (409 if a routine or workout still uses it). Routines need exercises to exist first.
2. **Routines:** create, list, get one (with exercises in order), rename, delete, add an exercise, and remove an exercise. Workouts can copy from routines, so these come first.
3. **Workouts:** start one (from a routine or as a one-off), list, get one, and delete. A workout needs a routine to copy from, but one-offs don't.
4. **Workout exercises:** add an exercise to a workout, swap two exercises, and remove one. Swaps only work on the session, so they come after workouts exist.
5. **Finish a workout:** set `ended_at` and choose whether to save the order to the routine. This locks the session's exercises, so it comes after swaps.
6. **Save a workout as a routine:** turns a finished one-off into a routine. It depends on finishing, so it comes after step 5.
7. **Sets:** log, edit, and delete sets on a workout exercise. Sets depend on workout exercises.
8. **Ownership tests:** check that every route returns 404 for another user's IDs and that the constraints reject bad data. Do this before Alembic and production.

The sections below are the reference for each step.

### 1. Exercises

| Method | Path | Purpose |
|---|---|---|
| GET | `/exercises` | List the exercise catalog |
| POST | `/exercises` | Add an exercise (only if users can create their own) |

### 2. Routines

Reusable templates. A workout changes a routine only if you choose to save the session's order when finishing.

| Method | Path | Purpose |
|---|---|---|
| POST | `/routines` | Create a routine |
| GET | `/routines` | List your routines |
| GET | `/routines/{routine_id}` | One routine, with its exercises in order |
| PATCH | `/routines/{routine_id}` | Rename |
| DELETE | `/routines/{routine_id}` | Delete |
| POST | `/routines/{routine_id}/exercises` | Add an exercise at a position |
| DELETE | `/routines/{routine_id}/exercises/{routine_exercise_id}` | Remove an exercise |

### 3. Workouts

One session. Starting a workout from a routine copies its exercises in, so later routine edits don't change past workouts.

| Method | Path | Purpose |
|---|---|---|
| POST | `/workouts` | Start a workout. Body: optional `name`, optional `routine_id`. Name defaults to the routine's name, or today's date for a one-off. Sets `started_at`. |
| GET | `/workouts` | List your workouts |
| GET | `/workouts/{workout_id}` | One workout, with its exercises and sets |
| POST | `/workouts/{workout_id}/finish` | Sets `ended_at`. Body: `save_order_to_routine` (boolean, default `false`). If `true`, the session's exercise order replaces the routine's order. If `false`, the routine is untouched. Not allowed if the session was already finished. Saving is rejected if the workout has no routine (one-offs) or the routine was deleted |
| POST | `/workouts/{workout_id}/save-as-routine` | Makes a finished workout into a new routine. Body: `name` (required). Copies its exercises in order. Rejected if the workout isn't finished. Returns 409 if you already have a routine with that name |
| DELETE | `/workouts/{workout_id}` | Delete |

### 4. Workout exercises

| Method | Path | Purpose |
|---|---|---|
| POST | `/workouts/{workout_id}/exercises` | Add an exercise to a workout |
| POST | `/workouts/{workout_id}/exercises/swap` | Swap two exercises in this session. Body: `from_position`, `to_position`. Both must exist. Rejected once the session is finished |
| DELETE | `/workouts/{workout_id}/exercises/{workout_exercise_id}` | Remove an exercise |

### 5. Sets

| Method | Path | Purpose |
|---|---|---|
| POST | `/workout-exercises/{workout_exercise_id}/sets` | Log a set (weight, reps, rir) |
| PATCH | `/sets/{set_id}` | Edit a set |
| DELETE | `/sets/{set_id}` | Delete a set |

### Open decisions

None right now.
