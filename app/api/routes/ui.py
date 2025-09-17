from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.openai_client import get_openai, is_initialized
from app.settings import get_settings

router = APIRouter(tags=["ui"]) 

templates = Jinja2Templates(directory="templates")


@router.get("/", response_class=HTMLResponse)
async def landing(request: Request):
	return templates.TemplateResponse("landing.html", {"request": request, "no_key": not is_initialized()})


@router.get("/simple", response_class=HTMLResponse)
async def simple_get(request: Request):
	return templates.TemplateResponse("simple.html", {"request": request, "answer": None, "question": "", "no_key": not is_initialized()})


@router.post("/ask", response_class=HTMLResponse)
async def ask(request: Request, question: str = Form(...)):
	settings = get_settings()
	if not is_initialized():
		return templates.TemplateResponse("simple.html", {"request": request, "answer": None, "question": question, "no_key": True})
	client = get_openai()
	messages = [{"role": "user", "content": question}]
	resp = await client.chat.completions.create(
		model=settings.chat_model,
		messages=messages,
		temperature=0.2,
	)
	answer = resp.choices[0].message.content
	return templates.TemplateResponse("simple.html", {"request": request, "answer": answer, "question": question, "no_key": False})


@router.get("/session", response_class=HTMLResponse)
async def session_get(request: Request):
	return templates.TemplateResponse("session.html", {"request": request, "no_key": not is_initialized()})


@router.get("/stt-ui", response_class=HTMLResponse)
async def stt_ui(request: Request):
	return templates.TemplateResponse("stt.html", {"request": request, "no_key": not is_initialized()})


@router.get("/tts-ui", response_class=HTMLResponse)
async def tts_ui(request: Request):
	return templates.TemplateResponse("tts.html", {"request": request, "no_key": not is_initialized()})
