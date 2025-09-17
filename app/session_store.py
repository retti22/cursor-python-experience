from __future__ import annotations
from typing import List, Dict
from redis.asyncio import Redis
import orjson

_memory_sessions: Dict[str, List[Dict[str, str]]] = {}

_redis: Redis | None = None

_PREFIX = "chat:session:"


def _key(session_id: str) -> str:
	return f"{_PREFIX}{session_id}"


def configure(redis: Redis | None) -> None:
	"""외부에서 Redis 백엔드를 주입한다."""
	global _redis
	_redis = redis


async def load_history(session_id: str) -> List[Dict[str, str]]:
	if _redis is not None:
		data = await _redis.get(_key(session_id))
		if data:
			return orjson.loads(data)
		return []
	return _memory_sessions.get(session_id, [])


async def save_history(session_id: str, messages: List[Dict[str, str]]) -> None:
	if _redis is not None:
		await _redis.set(_key(session_id), orjson.dumps(messages))
		return
	_memory_sessions[session_id] = messages
