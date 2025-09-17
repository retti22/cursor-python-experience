from fastapi import APIRouter, UploadFile, File, HTTPException, Query, Depends
from fastapi.responses import JSONResponse

from app.dependencies.service_dependencies import get_audio_service
from app.services.audio_service import AudioService

router = APIRouter(tags=["audio"]) 


@router.post("/stt")
async def stt(
    file: UploadFile = File(...),
    audio_service: AudioService = Depends(get_audio_service)
):
    """Convert speech to text"""
    try:
        return await audio_service.speech_to_text(file)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/tts")
async def tts(
    text: str = Query(..., description="음성으로 변환할 텍스트"),
    voice: str | None = Query(None, description="음성 이름(기본값은 .env의 TTS_VOICE)"),
    filename: str | None = Query(None, description="저장할 파일명(mp3). 확장자 자동 추가"),
    audio_service: AudioService = Depends(get_audio_service)
):
    """Convert text to speech"""
    try:
        result = await audio_service.text_to_speech(text, voice, filename)
        return JSONResponse(result)
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e))
