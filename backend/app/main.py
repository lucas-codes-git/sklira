from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from app.api.routes import (
    auth_router,
    exercises_router,
    muscle_groups_router,
    routines_router,
    sets_router,
    users_router,
    workout_exercises_router,
    workouts_router,
)
from app.db.session import create_db_and_tables
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

STATIC_DIR = Path(__file__).resolve().parents[1] / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(router=users_router)
app.include_router(router=auth_router)
app.include_router(router=exercises_router)
app.include_router(router=muscle_groups_router)
app.include_router(router=routines_router)
app.include_router(router=workouts_router)
app.include_router(router=workout_exercises_router)
app.include_router(router=sets_router)
app.mount(
    "/",
    StaticFiles(directory=STATIC_DIR, html=True, check_dir=False),
    name="frontend",
)


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8080, reload=True)
