.PHONY: venv install run start stop health logs migrate

VENV=.venv
UVICORN=$(VENV)/bin/uvicorn
PY=$(VENV)/bin/python
PIP=$(VENV)/bin/pip

venv:
	python3 -m venv $(VENV)
	@echo "[ok] venv created"

install: $(VENV)
	$(PIP) install -r requirements.txt
	@echo "[ok] deps installed"

run: $(VENV)
	APP_HOST=127.0.0.1 APP_PORT=8000 $(UVICORN) app.main:app --reload

start: $(VENV)
	APP_HOST=127.0.0.1 APP_PORT=8000 $(UVICORN) app.main:app --reload >/tmp/uvicorn.log 2>&1 & echo $$! && sleep 1 && make -s health

stop:
	-pkill -f "uvicorn app.main:app" || true
	-@lsof -ti:8000 | xargs kill -9 2>/dev/null || true
	@echo "[ok] server stopped"

health:
	@curl -s http://127.0.0.1:8000/health || echo "server not responding"

logs:
	@tail -f /tmp/uvicorn.log

migrate: $(VENV)
	$(PY) -m app.migrate
