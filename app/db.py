from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy import text

_engine: AsyncEngine | None = None
_Session: async_sessionmaker[AsyncSession] | None = None


async def create_engine(database_url: str) -> AsyncEngine:
	engine = create_async_engine(database_url, echo=False, future=True)
	async with engine.begin() as conn:
		# Ensure pgvector extension
		await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
	return engine


def configure_session(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
	return async_sessionmaker(engine, expire_on_commit=False)


def get_engine() -> AsyncEngine:
	assert _engine is not None, "Engine is not initialized"
	return _engine


def get_session_maker() -> async_sessionmaker[AsyncSession]:
	assert _Session is not None, "Session maker is not initialized"
	return _Session


async def get_db() -> AsyncGenerator[AsyncSession, None]:
	Session = get_session_maker()
	async with Session() as session:
		yield session


async def init_db(database_url: str) -> None:
	global _engine, _Session
	_engine = await create_engine(database_url)
	_Session = configure_session(_engine)


async def close_db() -> None:
	global _engine
	if _engine is not None:
		await _engine.dispose()
		_engine = None
