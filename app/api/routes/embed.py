from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.schemas import EmbedRequest, EmbedResponse
from app.dependencies.service_dependencies import get_embedding_service
from app.services.embedding_service import EmbeddingService

router = APIRouter(tags=["embed"]) 


@router.post("/embed", response_model=EmbedResponse)
async def create_embedding(
    payload: EmbedRequest, 
    db: AsyncSession = Depends(get_db),
    embedding_service: EmbeddingService = Depends(get_embedding_service)
):
    """Create and store embedding"""
    try:
        return await embedding_service.create_embedding(payload, db)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
