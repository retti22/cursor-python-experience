from typing import AsyncGenerator
from fastapi import HTTPException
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
	if _Session is None:
		raise RuntimeError("Session maker is not initialized. Call init_db() before requesting sessions.")
	return _Session


async def get_db() -> AsyncGenerator[AsyncSession, None]:
	if _Session is None:
		raise HTTPException(status_code=503, detail="데이터베이스 연결이 비활성화되었습니다 (SKIP_DB=true).")
	Session = _Session
	async with Session() as session:
		yield session


async def init_db(database_url: str) -> None:
	global _engine, _Session
	_engine = await create_engine(database_url)
	_Session = configure_session(_engine)


async def close_db() -> None:
	global _engine, _Session
	if _engine is not None:
		await _engine.dispose()
		_engine = None
	_Session = None
