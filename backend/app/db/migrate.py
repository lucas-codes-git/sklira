from pathlib import Path

import app.db.models  # noqa: F401
from app.core.config import settings
from app.db.base import Base
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

MIGRATIONS_DIR = Path(__file__).resolve().parents[2] / "migrations"
MIGRATION_LOCK_ID = 743920615
STATEMENT_SEPARATOR = "-- migration-statement"


async def apply_migrations(engine: AsyncEngine) -> None:
    migration_files = sorted(MIGRATIONS_DIR.glob("[0-9][0-9][0-9]_*.sql"))
    if not migration_files:
        raise RuntimeError(f"No SQL migrations found in {MIGRATIONS_DIR}")

    async with engine.begin() as connection:
        await connection.execute(
            text("SELECT pg_advisory_xact_lock(:lock_id)"),
            {"lock_id": MIGRATION_LOCK_ID},
        )
        await connection.run_sync(Base.metadata.create_all)
        await connection.exec_driver_sql(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version VARCHAR(255) PRIMARY KEY,
                applied_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now()
            )
            """
        )
        applied = set(
            (
                await connection.scalars(text("SELECT version FROM schema_migrations"))
            ).all()
        )

        for migration_file in migration_files:
            if migration_file.name in applied:
                continue

            statements = migration_file.read_text(encoding="utf-8").split(
                STATEMENT_SEPARATOR
            )
            for statement in statements:
                statement = statement.strip()
                if statement:
                    await connection.exec_driver_sql(statement)

            await connection.execute(
                text("INSERT INTO schema_migrations (version) VALUES (:version)"),
                {"version": migration_file.name},
            )
            print(f"Applied {migration_file.name}")


async def main() -> None:
    engine = create_async_engine(settings.DEV_DB_URL)
    try:
        await apply_migrations(engine)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
