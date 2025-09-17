"""
Search service for semantic search operations
"""
from typing import List

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.schemas import SearchItem, SearchResponse
from .base_service import BaseService


class SearchService(BaseService):
    """Service for search operations"""
    
    async def semantic_search(
        self, 
        query: str, 
        top_k: int, 
        db: AsyncSession
    ) -> SearchResponse:
        """Perform semantic search"""
        self._validate_openai_key()
        
        if not query:
            raise ValueError("query is required")
        
        # Generate query embedding
        embedding_response = await self.openai_client.embeddings.create(
            model=self.settings.embedding_model, 
            input=query
        )
        query_vector = embedding_response.data[0].embedding
        
        # Search similar documents
        sql = text("""
            SELECT id, text, meta, 1 - (embedding <#> :qvec) AS score
            FROM documents
            ORDER BY embedding <#> :qvec
            LIMIT :k
        """)
        
        result = await db.execute(sql, {"qvec": query_vector, "k": top_k})
        
        items = []
        for row in result.fetchall():
            items.append(SearchItem(
                id=row.id, 
                text=row.text, 
                meta=row.meta, 
                score=float(row.score)
            ))
        
        return SearchResponse(results=items)


