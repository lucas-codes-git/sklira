# Sklira

I made this app because every workout tracker I try to use does too much. They add a social media aspect to it or make creating simple workouts or exercises have so many steps. Simply put I wanted an app that didn't demand much from the user.

## Run locally

You need Docker Desktop with Compose and Git Bash.

1. Copy the backend settings template and replace the example database password and JWT secret:

   ```bash
   cp backend/.env.example backend/.env
   ```

2. Start the app from the repository root:

   ```bash
   bash start.sh
   ```

Open the app at [http://127.0.0.1:5173](http://127.0.0.1:5173). The API documentation is at [http://127.0.0.1:8080/docs](http://127.0.0.1:8080/docs).

The script starts the PostgreSQL container and the API and frontend containers. The database stays running when you stop the script. Use `bash start.sh -d` to run the API and frontend in the background.

Keep `backend/.env` local; it contains credentials and is excluded from Git. See [backend/README.md](backend/README.md) for backend configuration and API details, and [frontend/README.md](frontend/README.md) for frontend development and build commands.

## Project layout

- `backend/` - FastAPI application, SQL migrations, and schema tests
- `frontend/` - React and TypeScript app
- `compose.yaml` and `start.sh` - local Docker development setup
