from app.core.config import settings
from app.db.migrate import apply_migrations
from app.db.models import User  # noqa: F401
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

engine = create_async_engine(settings.DEV_DB_URL)
sessionmaker = async_sessionmaker(engine, expire_on_commit=False)


async def create_db_and_tables():
    await apply_migrations(engine)


async def get_session():
    async with sessionmaker() as session:
        yield session
