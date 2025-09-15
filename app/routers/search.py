from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from ..db import get_db
from ..openai_client import get_openai
from ..schemas import SearchResponse, SearchItem
from ..settings import get_settings

router = APIRouter(prefix="", tags=["search"]) 


@router.get("/search", response_model=SearchResponse)
async def semantic_search(q: str = Query(...), top_k: int = Query(5, ge=1, le=50), db: AsyncSession = Depends(get_db)):
	settings = get_settings()
	client = get_openai()
	if not q:
		raise HTTPException(status_code=400, detail="q is required")

	emb = await client.embeddings.create(model=settings.embedding_model, input=q)
	query_vec = emb.data[0].embedding

	# pgvector: <-> is L2 distance by default with ivfflat/hnsw, else cosine if configured
	sql = text(
		"""
		SELECT id, text, metadata, 1 - (embedding <#> :qvec) AS score
		FROM documents
		ORDER BY embedding <#> :qvec
		LIMIT :k
		"""
	)
	res = await db.execute(sql, {"qvec": query_vec, "k": top_k})
	items = []
	for row in res.fetchall():
		items.append(SearchItem(id=row.id, text=row.text, metadata=row.metadata, score=float(row.score)))
	return SearchResponse(results=items)
