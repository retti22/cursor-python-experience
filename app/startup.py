
# 앱 시작/종료 시 리소스 관리
from redis.asyncio import Redis
from .settings import Settings
from .db import init_db, close_db
from .openai_client import init_openai, close_openai
from . import session_store

# Redis 클라이언트 전역 변수
redis_client: Redis | None = None

# 앱 시작 시 리소스 초기화
async def init_resources(settings: Settings) -> None:
	global redis_client
	# DB 연결 초기화
	if not settings.skip_db:
		await init_db(settings.database_url)
	# Redis 연결 초기화
	if not settings.skip_redis:
		redis_client = Redis.from_url(settings.redis_url, decode_responses=False)
		session_store.configure(redis_client)
	else:
		redis_client = None
		session_store.configure(None)
	# OpenAI 클라이언트 초기화
	await init_openai(settings.openai_api_key)

# 앱 종료 시 리소스 안전하게 종료
async def shutdown_resources() -> None:
	global redis_client
	await close_db()
	if redis_client is not None:
		await redis_client.aclose()
		redis_client = None
	session_store.configure(None)
	await close_openai()
