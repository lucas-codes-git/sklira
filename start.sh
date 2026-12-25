#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DB_CONTAINER="skliradb"
DB_VOLUME="skliradb-data"
DB_IMAGE="postgres:17"

for tool in docker; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    echo "Missing required command: $tool" >&2
    exit 1
  fi
done

if command -v python3 >/dev/null 2>&1; then
  PYTHON="python3"
elif command -v python >/dev/null 2>&1; then
  PYTHON="python"
else
  echo "Missing required command: python3 or python" >&2
  exit 1
fi

if ! docker compose version >/dev/null 2>&1; then
  echo "Docker Compose is required. Update Docker Desktop and try again." >&2
  exit 1
fi

if ! docker info >/dev/null 2>&1; then
  echo "Docker is not running. Start Docker Desktop and try again." >&2
  exit 1
fi

if [[ ! -f "$ROOT_DIR/backend/.env" ]]; then
  echo "Missing backend/.env. Create it using the settings in backend/README.md." >&2
  exit 1
fi

DATABASE_SETTINGS="$(
  "$PYTHON" - "$ROOT_DIR/backend/.env" <<'PY'
from pathlib import Path
import shlex
import sys
from urllib.parse import quote, unquote, urlparse

database_url = None
for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    if line.startswith("DEV_DB_URL="):
        database_url = line.split("=", 1)[1].strip().strip("\"'")
        break

if not database_url:
    raise SystemExit("DEV_DB_URL is missing from backend/.env")

parsed_url = urlparse(database_url)
if not parsed_url.username or not parsed_url.password or not parsed_url.path.strip("/"):
    raise SystemExit("DEV_DB_URL must include a user, password, and database name")

user = unquote(parsed_url.username)
password = unquote(parsed_url.password)
database = unquote(parsed_url.path.lstrip("/"))
port = parsed_url.port or 5432
connection_url = parsed_url._replace(
    netloc=f"{quote(user, safe='')}:{quote(password, safe='')}@host.docker.internal:{port}"
).geturl()

settings = {
    "DB_USER": user,
    "DB_PASSWORD": password,
    "DB_NAME": database,
    "DB_PORT": str(port),
    "CONTAINER_DB_URL": connection_url,
}
for name, value in settings.items():
    print(f"{name}={shlex.quote(value)}")
PY
)"
eval "$DATABASE_SETTINGS"
export CONTAINER_DB_URL

if docker container inspect "$DB_CONTAINER" >/dev/null 2>&1; then
  echo "Starting existing database container: $DB_CONTAINER"
  docker start "$DB_CONTAINER" >/dev/null
else
  echo "Creating database container: $DB_CONTAINER"
  export POSTGRES_USER="$DB_USER"
  export POSTGRES_PASSWORD="$DB_PASSWORD"
  export POSTGRES_DB="$DB_NAME"
  docker run --detach \
    --name "$DB_CONTAINER" \
    --publish "$DB_PORT:5432" \
    --volume "$DB_VOLUME:/var/lib/postgresql/data" \
    --env POSTGRES_USER \
    --env POSTGRES_PASSWORD \
    --env POSTGRES_DB \
    "$DB_IMAGE" >/dev/null
  unset POSTGRES_PASSWORD
fi

echo "Waiting for PostgreSQL..."
database_ready=0
for attempt in {1..30}; do
  if docker exec "$DB_CONTAINER" pg_isready -U "$DB_USER" -d "$DB_NAME" >/dev/null 2>&1; then
    database_ready=1
    break
  fi
  sleep 1
done

if [[ "$database_ready" -ne 1 ]]; then
  echo "PostgreSQL did not become ready in time. Check the $DB_CONTAINER container logs." >&2
  exit 1
fi

echo "Building and starting the Sklira API and frontend..."
echo "Frontend: http://127.0.0.1:5173"
echo "Backend docs: http://127.0.0.1:8080/docs"
echo "Press Ctrl+C to stop the API and frontend. The database container will stay running."
docker compose -f "$ROOT_DIR/compose.yaml" up --build "$@"
