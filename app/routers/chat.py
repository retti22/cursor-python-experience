from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from ..db import get_db
from ..openai_client import get_openai
from ..schemas import ChatRequest, ChatResponse
from ..settings import get_settings

router = APIRouter(prefix="", tags=["chat"]) 


@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest, db: AsyncSession = Depends(get_db)):
	settings = get_settings()
	client = get_openai()

	messages = [{"role": m.role, "content": m.content} for m in payload.messages]

	context_snippets: list[str] = []
	if payload.use_context and payload.messages:
		# 마지막 user content를 쿼리로 사용
		last_user = next((m.content for m in reversed(payload.messages) if m.role == "user"), None)
		if last_user:
			emb = await client.embeddings.create(model=settings.embedding_model, input=last_user)
			qvec = emb.data[0].embedding
			sql = text(
				"""
				SELECT text, 1 - (embedding <#> :qvec) AS score
				FROM documents
				ORDER BY embedding <#> :qvec
				LIMIT :k
				"""
			)
			res = await db.execute(sql, {"qvec": qvec, "k": payload.top_k})
			context_snippets = [row.text for row in res.fetchall()]

	if context_snippets:
		messages = [
			{"role": "system", "content": "다음은 관련 문서 발췌입니다. 답변에 참고하세요:\n" + "\n---\n".join(context_snippets)}
		] + messages

	resp = await client.chat.completions.create(
		model=settings.chat_model,
		messages=messages,
		temperature=0.2,
	)
	content = resp.choices[0].message.content
	return ChatResponse(content=content)
