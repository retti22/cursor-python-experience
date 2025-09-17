"""API 라우터 패키지 초기화."""
from fastapi import APIRouter

from .routes import audio, chat, chat_session, embed, search, ui

api_router = APIRouter()

api_router.include_router(embed.router)
api_router.include_router(search.router)
api_router.include_router(chat.router)
api_router.include_router(chat_session.router)
api_router.include_router(audio.router)
api_router.include_router(ui.router)

__all__ = ["api_router"]
