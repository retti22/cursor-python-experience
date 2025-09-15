from contextlib import asynccontextmanager
from fastapi import FastAPI
from .settings import Settings, get_settings
from .startup import init_resources, shutdown_resources
from .routers import embed, search, chat


@asynccontextmanager
async def lifespan(app: FastAPI):
	settings: Settings = get_settings()
	await init_resources(settings)
	try:
		yield
	finally:
		await shutdown_resources()


app = FastAPI(title="OpenAI + pgvector + Redis Sample", version="0.1.0", lifespan=lifespan)

# Routers
app.include_router(embed.router)
app.include_router(search.router)
app.include_router(chat.router)


@app.get("/health")
async def health() -> dict:
	return {"status": "ok"}
