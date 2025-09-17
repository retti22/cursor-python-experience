from typing import Optional
from openai import AsyncOpenAI

_client: Optional[AsyncOpenAI] = None


async def init_openai(api_key: str) -> None:
	global _client
	# API 키가 없으면 초기화 생략
	if not api_key:
		_client = None
		return
	_client = AsyncOpenAI(api_key=api_key)


async def close_openai() -> None:
	global _client
	_client = None


def get_openai() -> AsyncOpenAI:
	assert _client is not None, "OpenAI client is not initialized"
	return _client


def is_initialized() -> bool:
	return _client is not None
