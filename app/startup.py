from typing import Any
from redis.asyncio import Redis
from .settings import Settings
from .db import init_db, close_db
from .openai_client import init_openai, close_openai

redis_client: Redis | None = None


async def init_resources(settings: Settings) -> None:
	global redis_client
	await init_db(settings.database_url)
	redis_client = Redis.from_url(settings.redis_url, decode_responses=False)
	await init_openai(settings.openai_api_key)


async def shutdown_resources() -> None:
	global redis_client
	await close_db()
	if redis_client is not None:
		await redis_client.aclose()
		redis_client = None
	await close_openai()
