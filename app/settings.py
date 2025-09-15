from functools import lru_cache
from pydantic import BaseModel
import os
from dotenv import load_dotenv


load_dotenv()


class Settings(BaseModel):
	app_host: str = os.getenv("APP_HOST", "0.0.0.0")
	app_port: int = int(os.getenv("APP_PORT", "8000"))

	database_url: str = os.getenv(
		"DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/pgvector_example"
	)

	redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

	openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
	embedding_model: str = os.getenv("TEXT_EMBEDDING_MODEL", "text-embedding-3-small")
	chat_model: str = os.getenv("CHAT_MODEL", "gpt-4o-mini")

	log_level: str = os.getenv("LOG_LEVEL", "INFO")


@lru_cache(maxsize=1)
def get_settings() -> "Settings":
	return Settings()
