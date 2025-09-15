from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import insert
from ..db import get_db
from ..openai_client import get_openai
from ..schemas import EmbedRequest, EmbedResponse
from ..models import Document
from ..settings import get_settings

router = APIRouter(prefix="", tags=["embed"]) 


@router.post("/embed", response_model=EmbedResponse)
async def create_embedding(payload: EmbedRequest, db: AsyncSession = Depends(get_db)):
	settings = get_settings()
	client = get_openai()

	if not payload.text:
		raise HTTPException(status_code=400, detail="text is required")

	emb = await client.embeddings.create(model=settings.embedding_model, input=payload.text)
	vector = emb.data[0].embedding

	stmt = (
		insert(Document)
		.values(text=payload.text, metadata=payload.metadata, embedding=vector)
		.returning(Document.id, Document.text, Document.metadata)
	)
	res = await db.execute(stmt)
	await db.commit()
	row = res.first()
	return EmbedResponse(id=row.id, text=row.text, metadata=row.metadata)
