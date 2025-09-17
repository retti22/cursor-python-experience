from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

from app.dependencies.service_dependencies import get_session_service
from app.services.session_service import SessionService

router = APIRouter(prefix="/chat-session", tags=["chat-session"]) 


class StartResponse(BaseModel):
    session_id: str


class SendRequest(BaseModel):
    session_id: str
    message: str


class SendResponse(BaseModel):
    session_id: str
    answer: str
    history_len: int


@router.post("/start", response_model=StartResponse)
async def start_session(
    session_service: SessionService = Depends(get_session_service)
):
    """Start a new chat session"""
    try:
        session_id = await session_service.start_session()
        return StartResponse(session_id=session_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/send", response_model=SendResponse)
async def send_message(
    payload: SendRequest,
    session_service: SessionService = Depends(get_session_service)
):
    """Send message in session"""
    try:
        result = await session_service.send_message(payload.session_id, payload.message)
        return SendResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
