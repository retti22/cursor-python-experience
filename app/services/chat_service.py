"""
Chat service for handling chat operations
"""
from typing import Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.schemas import ChatRequest, ChatResponse
from .base_service import BaseService


class ChatService(BaseService):
    """Service for chat operations"""
    
    async def chat_with_context(
        self, 
        payload: ChatRequest, 
        db: AsyncSession
    ) -> ChatResponse:
        """Chat with RAG context"""
        self._validate_openai_key()
        
        messages = [{"role": m.role, "content": m.content} for m in payload.messages]
        
        # Get context if requested
        context_snippets = []
        if payload.use_context and payload.messages:
            context_snippets = await self._get_context_snippets(
                payload.messages, db, payload.top_k
            )
        
        # Add context to messages
        if context_snippets:
            context_message = {
                "role": "system", 
                "content": "다음은 관련 문서 발췌입니다. 답변에 참고하세요:\n" + "\n---\n".join(context_snippets)
            }
            messages = [context_message] + messages
        
        # Get OpenAI response
        response = await self.openai_client.chat.completions.create(
            model=self.settings.chat_model,
            messages=messages,
            temperature=0.2,
        )
        
        content = response.choices[0].message.content
        return ChatResponse(content=content)
    
    async def chat_direct(self, payload: ChatRequest) -> ChatResponse:
        """Direct chat without context"""
        self._validate_openai_key()
        
        messages = [{"role": m.role, "content": m.content} for m in payload.messages]
        
        response = await self.openai_client.chat.completions.create(
            model=self.settings.chat_model,
            messages=messages,
            temperature=0.2,
        )
        
        content = response.choices[0].message.content
        return ChatResponse(content=content)
    
    async def _get_context_snippets(
        self, 
        messages: List[Any], 
        db: AsyncSession, 
        top_k: int
    ) -> List[str]:
        """Get relevant context snippets from database"""
        # Get last user message
        last_user = next(
            (m.content for m in reversed(messages) if m.role == "user"), 
            None
        )
        
        if not last_user:
            return []
        
        try:
            # Generate embedding
            emb = await self.openai_client.embeddings.create(
                model=self.settings.embedding_model, 
                input=last_user
            )
            query_vector = emb.data[0].embedding
            
            # Search similar documents
            sql = text("""
                SELECT text, 1 - (embedding <#> :qvec) AS score
                FROM documents
                ORDER BY embedding <#> :qvec
                LIMIT :k
            """)
            
            result = await db.execute(sql, {"qvec": query_vector, "k": top_k})
            return [row.text for row in result.fetchall()]
            
        except Exception:
            # Return empty context if DB query fails
            return []


