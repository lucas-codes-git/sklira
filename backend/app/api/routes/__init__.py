from .auth import router as auth_router  # noqa: F401
from .exercises import (  # noqa: F401
    muscle_groups_router,
    router as exercises_router,
)
from .routines import router as routines_router  # noqa: F401
from .sets import router as sets_router  # noqa: F401
from .users import router as users_router  # noqa: F401
from .workout_exercises import router as workout_exercises_router  # noqa: F401
from .workouts import router as workouts_router  # noqa: F401
