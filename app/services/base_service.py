"""
Base service class for common functionality
"""
from abc import ABC
from typing import Optional

from openai import AsyncOpenAI

from app.openai_client import get_openai, is_initialized
from app.settings import Settings, get_settings


class BaseService(ABC):
    """Base service class with common dependencies"""
    
    def __init__(self):
        self._settings: Optional[Settings] = None
        self._openai_client: Optional[AsyncOpenAI] = None
    
    @property
    def settings(self) -> Settings:
        """Lazy load settings"""
        if self._settings is None:
            self._settings = get_settings()
        return self._settings

    @property
    def openai_client(self) -> AsyncOpenAI:
        """Lazy load OpenAI client"""
        if self._openai_client is None:
            if not is_initialized():
                raise ValueError("OpenAI client not initialized")
            self._openai_client = get_openai()
        return self._openai_client
    
    def _validate_openai_key(self) -> None:
        """Validate OpenAI API key is available"""
        if not is_initialized():
            raise ValueError("OPENAI_API_KEY가 설정되어 있지 않습니다.")


