from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase


DB_URL = "sqlite+aiosqlite:///project.db"

engine = create_async_engine(DB_URL)
session = async_sessionmaker(engine)


class Base(DeclarativeBase):
    pass


async def init_db() -> None:
    from project import models

    async with engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)
