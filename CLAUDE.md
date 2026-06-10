# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

---

## Commands

```bash
# Install dependencies (from project root)
make install             # or: cd backend && pip install -r requirements.txt

# Run dev server (http://localhost:8000, docs at /docs)
make run                 # or: cd backend && uvicorn app.main:app --reload --port 8000

# Run all tests
make test                # or: cd backend && pytest tests/ -v --cov=app

# Run a single test file
make test-file FILE=test_resumes.py

# Migrations (run from backend/ or use make targets)
make migrate-create MSG="describe the change"
make migrate-up          # applies all pending migrations
make migrate-down        # rolls back one migration

# Serve frontend
make frontend            # http://localhost:5500
```

Always run pytest from the `backend/` directory (or via `make test`) so `app.*` imports resolve correctly.

---

## Architecture

### Repository Layout
```
backend/
  app/
    config.py          ← ALL settings and tunable values — edit here or via .env
    main.py            ← App factory: CORS, rate limiting, router mounting
    core/
      auth.py          ← get_current_user FastAPI dependency (Supabase JWT validation)
      database.py      ← SQLModel engine + get_session dependency
    models/
      resume.py        ← SQLModel table definitions (single file, avoids circular imports)
    schemas/
      resume.py        ← Pydantic Create/Update/Response shapes for resumes
      sections.py      ← SectionType enum + schemas for sections, experiences, education
    routes/            ← Thin HTTP handlers — no SQL, call services only
    services/
      resume.py        ← All DB operations and ownership enforcement
      utils.py         ← calculate_word_count(), calculate_completeness() — pure functions
  tests/
    conftest.py        ← SQLite in-memory DB + mocked auth (no real Supabase needed)
alembic/
  env.py               ← Imports all models, reads DATABASE_URL from config
frontend/
  js/config.js         ← SUPABASE_URL and SUPABASE_ANON_KEY for the frontend
  index.html           ← Login/signup page (vanilla JS + Supabase JS v2)
docs/
  PHASE1_PLAN.md       ← Full plan with schema, API spec, week-by-week tasks
  PROGRESS.md          ← Checklist tracking what's done and what's pending
  ARCHITECTURE.md      ← Design decisions and request lifecycle diagrams
```

### Key Design Rules
- **No summary section** — generated on-demand by LLM (Phase 3). `SectionType` enum excludes it.
- **Two storage strategies**: flat sections (`resume_sections` table with JSONB) for personal/skills/projects etc.; structured tables (`experiences`, `education`) for ordered entries with individual metadata.
- **Completeness is always recalculated** on every section write via `_refresh_completeness()` in `services/resume.py`. Weights and optimal word counts are in `config.py`.
- **Ownership enforced in the service layer**: every service function calls `_get_resume_or_404()` which checks `resume.user_id == user_id`.
- **Auth is Supabase-only**: `core/auth.py` calls `supabase_admin.auth.get_user(token)`. We never touch passwords.

### Adding a New Section Type
1. Add the type to `SectionType` enum in `schemas/sections.py`
2. Add its weight to `COMPLETENESS_WEIGHTS` in `config.py` (adjust others to keep sum = 100)
3. Add its optimal word count to `OPTIMAL_WORDS` in `config.py`

### Adding a New Model/Table
1. Add the SQLModel class to `models/resume.py`
2. Add the import to `alembic/env.py` so Alembic detects it
3. Run `make migrate-create MSG="description"` then `make migrate-up`

### Testing Pattern
Tests use SQLite in-memory (no Supabase connection required). Auth dependency is overridden in `conftest.py` to return `TEST_USER`. To test a new route, use the `client` and `auth_headers` fixtures:
```python
def test_my_endpoint(client, auth_headers):
    resp = client.post("/api/v1/...", headers=auth_headers, json={...})
    assert resp.status_code == 201
```

### Environment / Config
- Copy `backend/.env.example` → `backend/.env` and fill in Supabase credentials
- Frontend config: edit `frontend/js/config.js` (SUPABASE_URL, SUPABASE_ANON_KEY, API_BASE_URL)
- All backend tunables (weights, rate limits, CORS origins) are in `backend/app/config.py`
