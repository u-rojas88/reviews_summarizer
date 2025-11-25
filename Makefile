PY=python3
PIP=pip
UVICORN=uvicorn
BACKEND=backend.app.main:app

.PHONY: venv install backend frontend dev

venv:
	$(PY) -m venv .venv
	. .venv/bin/activate

install:
	. .venv/bin/activate && $(PIP) install -r requirements.txt

backend:
	. .venv/bin/activate && $(UVICORN) $(BACKEND) --reload

frontend:
	cd frontend && npm install && npm run dev -- --host

dev:
	@echo "Run backend and frontend in separate terminals:"
	@echo "make backend" && echo "make frontend"
