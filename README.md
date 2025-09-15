# FastAPI + OpenAI + Postgres(pgvector) + Redis 샘플

## 요구사항
- Python 3.10+
- Postgres 15+ (pgvector 확장 설치)
- Redis 6+

```bash
# pgvector 확장 설치 예시 (Ubuntu/Debian)
sudo apt-get install -y postgresql-15-pgvector
# 또는 수동 설치: https://github.com/pgvector/pgvector
```

## 환경변수
`.env.example`를 복사해 값을 채워주세요.

```bash
cp .env.example .env
```

## 설치 및 실행
```bash
pip install -r requirements.txt
uvicorn app.main:app --host ${APP_HOST:-0.0.0.0} --port ${APP_PORT:-8000} --reload
```

## 엔드포인트
- POST `/embed` 텍스트 임베딩 생성 및 저장
- GET `/search` 쿼리와 유사 문서 검색
- POST `/chat` OpenAI Chat API 프록시 (선택적으로 RAG 컨텍스트 포함)

## 간단 테스트
```bash
# 문서 등록
curl -X POST localhost:8000/embed -H 'Content-Type: application/json' \
  -d '{"text":"이것은 첫 번째 문서입니다.", "metadata":{"lang":"ko"}}'

# 검색
curl "localhost:8000/search?q=첫%20번째&top_k=5"

# 채팅
curl -X POST localhost:8000/chat -H 'Content-Type: application/json' \
  -d '{"messages":[{"role":"user","content":"안녕"}], "use_context": false}'
```
