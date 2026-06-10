# Resume Tailoring SaaS — Development Commands
# Run from the project root directory.

.PHONY: run test test-file migrate-create migrate-up migrate-down migrate-status install frontend frontend-install frontend-dev frontend-build

CONDA = /home/shashank/miniforge3/bin/conda
CONDA_RUN = $(CONDA) run --no-capture-output -n master-resume

# ── Backend ───────────────────────────────────────────────────

## Start the development server with auto-reload
run:
	cd backend && $(CONDA_RUN) uvicorn app.main:app --reload --port 8000

## Run all tests with coverage
test:
	cd backend && $(CONDA_RUN) pytest tests/ -v --cov=app --cov-report=term-missing

## Run a specific test file: make test-file FILE=test_resumes.py
test-file:
	cd backend && $(CONDA_RUN) pytest tests/$(FILE) -v

## Install Python dependencies
install:
	$(CONDA_RUN) pip install -r backend/requirements.txt

# ── Database Migrations ───────────────────────────────────────

## Create a new migration: make migrate-create MSG="add skills table"
migrate-create:
	cd backend && $(CONDA_RUN) alembic revision --autogenerate -m "$(MSG)"

## Apply all pending migrations
migrate-up:
	cd backend && $(CONDA_RUN) alembic upgrade head

## Roll back the last migration
migrate-down:
	cd backend && $(CONDA_RUN) alembic downgrade -1

## Show current migration status
migrate-status:
	cd backend && $(CONDA_RUN) alembic current

# ── Frontend ──────────────────────────────────────────────────

## Serve the old vanilla-JS frontend (Phase 1 fallback)
frontend-legacy:
	python3 -m http.server 5500 --directory frontend

## Install Next.js frontend dependencies
frontend-install:
	cd frontend && npm install

## Run the Next.js dev server on http://localhost:3000
frontend:
	cd frontend && npm run dev

## Build the Next.js frontend for production
frontend-build:
	cd frontend && npm run build
