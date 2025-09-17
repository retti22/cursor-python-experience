from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.schemas import SearchResponse
from app.dependencies.service_dependencies import get_search_service
from app.services.search_service import SearchService

router = APIRouter(tags=["search"]) 


@router.get("/search", response_model=SearchResponse)
async def semantic_search(
    q: str = Query(...), 
    top_k: int = Query(5, ge=1, le=50), 
    db: AsyncSession = Depends(get_db),
    search_service: SearchService = Depends(get_search_service)
):
    """Perform semantic search"""
    try:
        return await search_service.semantic_search(q, top_k, db)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
