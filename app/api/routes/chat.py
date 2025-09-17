from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.schemas import ChatRequest, ChatResponse
from app.dependencies.service_dependencies import get_chat_service
from app.services.chat_service import ChatService

router = APIRouter(tags=["chat"]) 


@router.post("/chat", response_model=ChatResponse)
async def chat(
    payload: ChatRequest, 
    db: AsyncSession = Depends(get_db),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Chat with RAG context"""
    try:
        return await chat_service.chat_with_context(payload, db)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/chat-direct", response_model=ChatResponse)
async def chat_direct(
    payload: ChatRequest,
    chat_service: ChatService = Depends(get_chat_service)
):
    """Direct chat without context"""
    try:
        return await chat_service.chat_direct(payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
