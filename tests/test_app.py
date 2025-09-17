import logging
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from langchain_community.llms import FakeListLLM
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import Runnable, RunnableLambda

# Add project root to PYTHONPATH
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
	sys.path.insert(0, str(ROOT))

os.environ.setdefault("SKIP_DB", "true")
os.environ.setdefault("SKIP_REDIS", "true")

from app.main import create_app  # noqa: E402

client = TestClient(create_app())
logger = logging.getLogger(__name__)


def build_stubbed_chain(expected_answer: str) -> Runnable:
	"""테스트용 LangChain 체인을 생성한다."""
	prompt = PromptTemplate.from_template("질문: {question}\n답변:")
	llm = FakeListLLM(responses=[expected_answer])
	return prompt | llm | StrOutputParser()


def build_name_chain(name_answer: str = "강진우입니다.") -> RunnableLambda:
	"""'이름'을 묻는 질문에 고정된 답을 주는 간단한 Runnable."""

	def _answer(inputs: dict[str, str]) -> str:
		question = inputs.get("question", "")
		if "이름" in question:
			return name_answer
		return "질문을 이해하지 못했습니다."

	return RunnableLambda(_answer)


def test_health_ok():
	resp = client.get("/health")
	assert resp.status_code == 200
	assert resp.json() == {"status": "ok"}


def test_chat_direct_without_key_returns_400():
	# OPENAI_API_KEY 미설정 가정
	if "OPENAI_API_KEY" in os.environ:
		os.environ.pop("OPENAI_API_KEY")
	resp = client.post("/chat-direct", json={
		"messages": [{"role": "user", "content": "안녕"}]
	})
	assert resp.status_code == 400
	assert "OPENAI_API_KEY" in resp.json()["detail"]


def test_langchain_demo_returns_stubbed_answer():
	"""FakeListLLM이 설정한 답변을 그대로 반환하는지 확인한다."""
	chain = build_stubbed_chain("LangChain 테스트 응답")
	answer = chain.invoke({"question": "LangChain 이해하고 싶어요"})
	logger.info("LangChain 체인 실행 결과: %s", answer)
	assert answer == "LangChain 테스트 응답"


def test_langchain_name_chain_returns_kang_jinwoo():
	"""'이름'을 묻는 질문에 '강진우입니다.'라고 답하는지 확인한다."""
	chain = build_name_chain()
	question = "너 이름이 뭐야?"
	answer = chain.invoke({"question": question})
	logger.info("이름 질문 체인 입력: %s, 결과: %s", question, answer)
	assert answer == "강진우입니다."
