"""
Service dependency injection functions
"""
from functools import lru_cache

from app.services.audio_service import AudioService
from app.services.chat_service import ChatService
from app.services.embedding_service import EmbeddingService
from app.services.search_service import SearchService
from app.services.session_service import SessionService


@lru_cache(maxsize=1)
def get_chat_service() -> ChatService:
    """Get chat service instance"""
    return ChatService()


@lru_cache(maxsize=1)
def get_audio_service() -> AudioService:
    """Get audio service instance"""
    return AudioService()


@lru_cache(maxsize=1)
def get_embedding_service() -> EmbeddingService:
    """Get embedding service instance"""
    return EmbeddingService()


@lru_cache(maxsize=1)
def get_search_service() -> SearchService:
    """Get search service instance"""
    return SearchService()


@lru_cache(maxsize=1)
def get_session_service() -> SessionService:
    """Get session service instance"""
    return SessionService()
