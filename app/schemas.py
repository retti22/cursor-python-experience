from typing import Any, Optional
from pydantic import BaseModel, Field


class EmbedRequest(BaseModel):
	text: str
	metadata: Optional[dict[str, Any]] = None


class EmbedResponse(BaseModel):
	id: int
	text: str
	metadata: Optional[dict[str, Any]] = None


class SearchQuery(BaseModel):
	q: str = Field(..., description="검색 쿼리 텍스트")
	top_k: int = 5


class SearchItem(BaseModel):
	id: int
	text: str
	score: float
	metadata: Optional[dict[str, Any]] = None


class SearchResponse(BaseModel):
	results: list[SearchItem]


class ChatMessage(BaseModel):
	role: str
	content: str


class ChatRequest(BaseModel):
	messages: list[ChatMessage]
	use_context: bool = False
	top_k: int = 3


class ChatResponse(BaseModel):
	content: str
