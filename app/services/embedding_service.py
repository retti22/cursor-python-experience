"""
Embedding service for vector operations
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import insert

from app.models import Document
from app.schemas import EmbedRequest, EmbedResponse
from .base_service import BaseService


class EmbeddingService(BaseService):
    """Service for embedding operations"""
    
    async def create_embedding(
        self, 
        payload: EmbedRequest, 
        db: AsyncSession
    ) -> EmbedResponse:
        """Create and store embedding"""
        self._validate_openai_key()
        
        if not payload.text:
            raise ValueError("text is required")
        
        # Generate embedding
        embedding_response = await self.openai_client.embeddings.create(
            model=self.settings.embedding_model, 
            input=payload.text
        )
        vector = embedding_response.data[0].embedding
        
        # Store in database
        stmt = (
            insert(Document)
            .values(text=payload.text, meta=payload.meta, embedding=vector)
            .returning(Document.id, Document.text, Document.meta)
        )
        
        result = await db.execute(stmt)
        await db.commit()
        row = result.first()
        
        return EmbedResponse(id=row.id, text=row.text, meta=row.meta)


