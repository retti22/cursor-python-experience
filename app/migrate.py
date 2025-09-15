import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from .db import init_db, close_db, get_engine
from .models import Base
from .settings import get_settings


async def run() -> None:
	settings = get_settings()
	await init_db(settings.database_url)
	engine = get_engine()
	async with engine.begin() as conn:
		await conn.run_sync(Base.metadata.create_all)
	await close_db()


if __name__ == "__main__":
	asyncio.run(run())
