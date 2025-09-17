
# 환경설정 및 환경변수 관리
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
	"""환경설정 클래스 (.env 및 환경변수 기반)."""

	model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

	app_host: str = Field(default="0.0.0.0", alias="APP_HOST")
	app_port: int = Field(default=8000, alias="APP_PORT")

	database_url: str = Field(
		default="postgresql+asyncpg://postgres:postgres@localhost:5432/pgvector_example",
		alias="DATABASE_URL",
	)
	redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")

	openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
	embedding_model: str = Field(default="text-embedding-3-small", alias="TEXT_EMBEDDING_MODEL")
	chat_model: str = Field(default="gpt-4o-mini", alias="CHAT_MODEL")

	# Audio
	stt_model: str = Field(default="gpt-4o-mini-transcribe", alias="STT_MODEL")
	tts_model: str = Field(default="gpt-4o-mini-tts", alias="TTS_MODEL")
	tts_voice: str = Field(default="alloy", alias="TTS_VOICE")

	log_level: str = Field(default="INFO", alias="LOG_LEVEL")

	# DB/Redis 연결 건너뛰기 옵션
	skip_db: bool = Field(default=False, alias="SKIP_DB")
	skip_redis: bool = Field(default=False, alias="SKIP_REDIS")


@lru_cache(maxsize=1)
def get_settings() -> "Settings":
	"""환경설정 인스턴스를 반환 (FastAPI Depends에서 재사용)."""
	return Settings()
