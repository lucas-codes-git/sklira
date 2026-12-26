# Sklira frontend

The frontend is a mobile-first React and TypeScript app built with Vite.

## Run the full app with Docker

From the repository root, run:

```bash
bash start.sh
```

This builds and starts the API and frontend containers, and starts the existing
`skliradb` database container (or creates it if it is missing). Docker Desktop
with Compose and `backend/.env` are required. The database uses the settings in
`DB_URL`; its data is stored in the `skliradb-data` volume when newly created.
The app is available at `http://127.0.0.1:5173`, with API docs at
`http://127.0.0.1:8080/docs`.
Frontend source files are bind-mounted into the container and watched by Vite,
so edits under `frontend/src` appear in the browser without rebuilding the image.
Add `-d` (`bash start.sh -d`) to run the containers in the background.

## Run locally without Docker

From this directory:

```powershell
npm install
npm run dev
```

The dev server is available at `http://127.0.0.1:5173`. It proxies `/api` requests
to the backend at `http://127.0.0.1:8080`, so start the backend before signing in.

## Build

```powershell
npm run build
npm run preview
```

The single-service production Docker image builds the frontend with a
same-origin API base URL. For a separately hosted frontend, set
`VITE_API_BASE_URL` to the backend base URL before building.
