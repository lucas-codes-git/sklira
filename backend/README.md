# Sklira Backend

FastAPI + SQLAlchemy (async) + Pydantic API for a fitness tracker. User authentication and the workout logging API are implemented.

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

The app applies numbered SQL migrations on startup. To run them without starting the API, use `uv run python -m app.db.migrate`.

Open http://localhost:8080/docs. To call protected routes, click Authorize and log in with your email and password.

## Configuration

Settings load from `backend/.env` (see `app/core/config.py`). The file is git-ignored. Supported keys:

- `ENV`: `dev` or `prod`
- `DB_URL`: SQLAlchemy URL using the `postgresql+psycopg://` driver
- `JWT_SECRET_KEY`: long random string, never committed
- `JWT_ALGORITHM`: for example `HS256`
- `ACCESS_TOKEN_EXPIRE_MINUTES`: integer

## Before production

- Back up the database and test SQL migrations against a production-like copy before deployment.
- Set `DB_URL` to the production database URL in the deployment environment.
- Load `JWT_SECRET_KEY` from the environment or a secrets manager, not a file.
- Add tests for register, login, and the 401/403/409 paths.

For a single Render Web Service, use the repository root and `backend/Dockerfile`.
The Docker build compiles the frontend and serves it from FastAPI on the same
origin, so the frontend uses relative API paths and does not need CORS.

## Database

The app stores users, exercises, muscle groups, routines, workouts, and sets. Users own their routines and workouts. Built-in exercises and muscle groups are shared.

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
Migration `002_builtin_exercises.sql` seeds the shared starter catalog and muscle targets. Shared exercises have `user_id = NULL`; user-created exercises belong to their creator. `GET /exercises` returns both shared exercises and the signed-in user's own exercises.

| Field | What it holds | Rules |
|---|---|---|
| `id` | Unique identifier | Created automatically |
| `user_id` | Who created it | Empty means built-in. Otherwise it's the creator |
| `name` | Exercise name | Up to 100 characters. Built-in names must be unique across the catalog. A user's own names must be unique among their exercises. |
| `muscle_targets` | Muscle groups the exercise works | Each target is marked `primary` or `secondary`. |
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
| `set_type` | Kind of set | `warmup`, `working` (default), or `failure` |
| `created_at` / `updated_at` | When it was logged and last changed | Set automatically |

## API reference

The endpoints below are implemented. All endpoints require authentication. Routine and workout data is scoped to the signed-in user; IDs belonging to another user return 404. The exercise catalog returns shared exercises and exercises owned by the signed-in user.

1. **Exercise catalog:** list exercises, create your own, and delete one of yours (409 if a routine or workout still uses it). Routines need exercises to exist first.
2. **Routines:** create, list, get one (with exercises in order), rename, delete, add an exercise, and remove an exercise. Workouts can copy from routines, so these come first.
3. **Workouts:** start one (from a routine or as a one-off), list, get one, and delete. A workout needs a routine to copy from, but one-offs don't.
4. **Workout exercises:** add an exercise to a workout, swap two exercises, and remove one. Swaps only work on the session, so they come after workouts exist.
5. **Finish a workout:** set `ended_at` and choose whether to save the order to the routine. This locks the session's exercises and sets, so it comes after swaps.
6. **Save a workout as a routine:** turns a finished one-off into a routine. It depends on finishing, so it comes after step 5.
7. **Sets:** log, edit, and delete sets on a workout exercise. Set type is `warmup`, `working`, or `failure`.
Routines copy their exercises into new workouts. Finished workouts cannot be edited; when finishing one, the client can choose whether to save its exercise order back to the source routine.

### 1. Exercises

| Method | Path | Purpose |
|---|---|---|
| GET | `/exercises` | List the exercise catalog |
| GET | `/exercises/{exercise_id}` | Get an exercise and its muscle targets |
| POST | `/exercises` | Add an exercise with optional primary/secondary muscle targets |
| PATCH | `/exercises/{exercise_id}` | Rename an exercise or change its muscle targets |
| DELETE | `/exercises/{exercise_id}` | Delete one of your exercises (409 if it is in a routine or workout) |
| GET | `/muscle-groups` | List the shared muscle-group catalog |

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

## Future plan: training analytics

The mobile-first workout tracker and workout logging API are implemented. The next
feature is user-scoped training analytics, using the same authenticated backend.

### Backend work

- Decide how weight units are represented (a user preference or a unit stored with each set) before calculating or comparing volume.
- Add user-scoped analytics services, response schemas, and read-only endpoints. Possible starting points:
  - `GET /analytics/overview?from=&to=` for workout count, training frequency, duration, and volume over a date range.
  - `GET /analytics/exercises/{exercise_id}?from=&to=` for exercise history, performance trends, and personal records.
- Define each metric precisely, including how volume is calculated, what counts as a personal record, and how unfinished workouts are treated.
- Keep stored timestamps in UTC and define how date ranges map to the user's local time.
- Test date ranges, empty history, incomplete workouts, unit handling, and user ownership.

### Frontend work

- Add a desktop analytics dashboard that requests aggregates from the backend and presents trends and records in charts.
- Decide whether gym use needs offline support.

### Decisions for analytics

- Weight-unit strategy and supported units.
- Exact volume and personal-record definitions.
- User time zone and date-range behavior.
- Responsive web app/PWA versus separate mobile and desktop clients; offline requirements.
