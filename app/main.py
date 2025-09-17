# FastAPI 공식 패턴에 맞는 앱 구성
"""
FastAPI 공식 패턴에 맞는 앱 구성
 - 앱 시작 시 환경설정 로딩 및 리소스 초기화(lifespan)
 - 라우터/미들웨어 등록
 - 앱 종료 시 리소스 안전하게 종료
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .api import api_router
from .middleware import add_exception_handlers
from .settings import get_settings
from .startup import init_resources, shutdown_resources


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    # 환경설정 로딩
    await init_resources(settings)  # DB/Redis/OpenAI 등 리소스 초기화
    try:
        yield
    finally:
        # 앱 종료 시 리소스 안전하게 종료
        await shutdown_resources()



def create_app() -> FastAPI:
    """FastAPI 애플리케이션 생성 팩토리."""

    application = FastAPI(
        title="OpenAI + pgvector + Redis Sample",
        version="0.1.0",
        lifespan=lifespan,
    )

    # 미들웨어 및 예외 핸들러 등록 (공통 에러 처리 등)
    add_exception_handlers(application)

    # 라우터 등록 (기능별 API 엔드포인트)
    application.include_router(api_router)

    # 정적 파일 제공 (예: STT/TTS 결과)
    application.mount("/data", StaticFiles(directory="data"), name="data")

    @application.get("/health")
    async def health() -> dict:
        """서버 상태 확인용 엔드포인트"""
        return {"status": "ok"}

    return application


app = create_app()
