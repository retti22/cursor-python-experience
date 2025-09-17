"""
Audio service for STT and TTS operations
"""
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, Any
from fastapi import UploadFile
from .base_service import BaseService


class AudioService(BaseService):
    """Service for audio operations (STT/TTS)"""
    
    def __init__(self):
        super().__init__()
        self.data_dir = "data"
        self.stt_dir = os.path.join(self.data_dir, "stt")
        self.tts_dir = os.path.join(self.data_dir, "tts")
        
        # Ensure directories exist
        os.makedirs(self.stt_dir, exist_ok=True)
        os.makedirs(self.tts_dir, exist_ok=True)
    
    async def speech_to_text(self, file: UploadFile) -> Dict[str, Any]:
        """Convert speech to text"""
        self._validate_openai_key()
        
        content = await file.read()
        
        response = await self.openai_client.audio.transcriptions.create(
            model=self.settings.stt_model,
            file=(file.filename, content),
        )
        
        text = response.text
        
        # Save to local file
        stem = os.path.splitext(file.filename or f"input_{uuid.uuid4().hex}")[0]
        output_path = os.path.join(self.stt_dir, f"{stem}.txt")
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(text)
        
        return {
            "text": text,
            "saved_path": output_path
        }
    
    async def text_to_speech(
        self, 
        text: str, 
        voice: str = None, 
        filename: str = None
    ) -> Dict[str, Any]:
        """Convert text to speech"""
        self._validate_openai_key()
        
        use_voice = voice or self.settings.tts_voice
        
        # Generate filename
        if filename:
            base = os.path.splitext(filename)[0]
        else:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            base = f"tts_{timestamp}_{uuid.uuid4().hex[:8]}"
        
        output_path = os.path.join(self.tts_dir, f"{base}.mp3")
        
        # Try non-streaming first
        try:
            response = await self.openai_client.audio.speech.create(
                model=self.settings.tts_model,
                voice=use_voice,
                input=text,
            )
            
            try:
                audio_bytes = await response.read()
            except TypeError:
                audio_bytes = response.read()
            
            with open(output_path, "wb") as f:
                f.write(audio_bytes)
            
            size = os.path.getsize(output_path)
            return {
                "saved_path": output_path,
                "voice": use_voice,
                "bytes": size,
                "mode": "non_stream"
            }
            
        except Exception as e1:
            # Fallback to streaming
            try:
                async with await self.openai_client.audio.speech.with_streaming_response.create(
                    model=self.settings.tts_model,
                    voice=use_voice,
                    input=text,
                ) as response:
                    await response.stream_to_file(Path(output_path))
                
                size = os.path.getsize(output_path) if os.path.exists(output_path) else 0
                return {
                    "saved_path": output_path,
                    "voice": use_voice,
                    "bytes": size,
                    "mode": "stream"
                }
                
            except Exception as e2:
                raise ValueError(f"TTS 합성 실패: {e1} | fallback: {e2}")



