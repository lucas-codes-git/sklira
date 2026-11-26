from fastapi import APIRouter

router = APIRouter(prefix="/routines", tags=["Routines"])


# Reusable templates. A routine is never changed by a workout.
#
#| Method | Path | Purpose |
#|---|---|---|
#| POST | `/routines` | Create a routine |
#| GET | `/routines` | List your routines |
#| GET | `/routines/{routine_id}` | One routine, with its exercises in order |
#| PATCH | `/routines/{routine_id}` | Rename |
#| DELETE | `/routines/{routine_id}` | Delete |
#| POST | `/routines/{routine_id}/exercises` | Add an exercise at a position |
#| PATCH | `/routines/{routine_id}/exercises/{routine_exercise_id}` | Change an exercise's position |
#| DELETE | `/routines/{routine_id}/exercises/{routine_exercise_id}` | Remove an exercise |
