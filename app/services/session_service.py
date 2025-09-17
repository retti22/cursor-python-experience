"""
Session service for chat session management
"""
import uuid
from typing import Any, Dict, List

from app.session_store import load_history, save_history
from .base_service import BaseService


class SessionService(BaseService):
    """Service for session management"""
    
    async def start_session(self) -> str:
        """Start a new chat session"""
        session_id = uuid.uuid4().hex
        await save_history(session_id, [])
        return session_id
    
    async def send_message(
        self, 
        session_id: str, 
        message: str
    ) -> Dict[str, Any]:
        """Send message in session"""
        self._validate_openai_key()
        
        # Load chat history
        history = await load_history(session_id)
        messages = history + [{"role": "user", "content": message}]
        
        # Get AI response
        response = await self.openai_client.chat.completions.create(
            model=self.settings.chat_model,
            messages=messages,
            temperature=0.2,
        )
        
        answer = response.choices[0].message.content
        messages.append({"role": "assistant", "content": answer})
        
        # Save updated history
        await save_history(session_id, messages)
        
        return {
            "session_id": session_id,
            "answer": answer,
            "history_len": len(messages)
        }


