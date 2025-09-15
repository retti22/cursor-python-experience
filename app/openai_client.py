from typing import Optional
from openai import AsyncOpenAI

_client: Optional[AsyncOpenAI] = None


async def init_openai(api_key: str) -> None:
	global _client
	_client = AsyncOpenAI(api_key=api_key)


async def close_openai() -> None:
	global _client
	_client = None


def get_openai() -> AsyncOpenAI:
	assert _client is not None, "OpenAI client is not initialized"
	return _client
