# Architecture Decisions Log

All significant architecture decisions are recorded here with rationale and impact.

---

## Decision 001 — LLM Provider: Groq (not Anthropic)
**Date:** 2026-02-27
**Decision:** Use Groq API with llama-3.3-70b-versatile (primary) and llama-3.1-8b-instant (fast)
**Rationale:** Ultra-fast inference (10-30s vs 60-90s) at lower cost. OpenAI-compatible API makes switching providers simple. No LangChain — direct httpx calls keep it simple and observable.
**Impact:** All LLM calls in `services/llm.py`. Config in `config.py` (GROQ_API_KEY, GROQ_BASE_URL, LLM_MODEL_PRIMARY, LLM_MODEL_FAST).
**Who decided:** KC (user preference stated in project brief)

---

## Decision 002 — No Summary Section in Master Resume
**Date:** 2026-02-27
**Decision:** Summary is excluded from `SectionType` enum — it is generated on-demand by LLM per target job.
**Rationale:** A static summary is generic. A tailored summary aligned to each JD is dramatically more effective. The LLM generates it fresh each time.
**Impact:** `schemas/sections.py` enum excludes `summary`. `services/llm.py` generates it in `generate_summary()`.
**Who decided:** KC (user preference stated in CLAUDE.md)

---

## Decision 003 — Two Storage Strategies for Resume Data
**Date:** 2026-02-27
**Decision:** Flat sections (personal, skills, projects, etc.) use `resume_sections` table with JSONB. Structured entries (experience, education) use dedicated tables.
**Rationale:** Sections are write-once or rarely updated. Experiences/education need ordering, metadata (dates, company), and structured querying.
**Impact:** Five tables total: master_resumes, resume_sections, experiences, education, generated_resumes.
**Who decided:** Phase 1 design (KC)

---

## Decision 004 — Async Background Generation
**Date:** 2026-02-27
**Decision:** Resume generation is async. `POST /generate/resume` returns 202 with status=pending. Client polls `GET /generate/{id}/status`.
**Rationale:** LLM pipeline takes 10-45 seconds. Synchronous HTTP would timeout. Polling is simple, frontend-friendly, and observable.
**Impact:** `services/generation.py` uses `asyncio.create_task()`. Frontend polls every 2 seconds.
**Who decided:** ARCHITECT agent

---

## Decision 005 — PDF via Tectonic (not WeasyPrint or PuppeteerPDF)
**Date:** 2026-02-27
**Decision:** LaTeX rendered by tectonic CLI. Template in `services/latex_template.py`.
**Rationale:** ATS-safe PDFs require single-column, no-graphics, parseable text. LaTeX+tectonic is the gold standard. WeasyPrint HTML→PDF is less reliable for ATS. Puppeteer is heavyweight.
**Impact:** `services/pdf.py` subprocess call. Requires tectonic installed on the server.
**Who decided:** ARCHITECT agent

---

## Decision 006 — Config-First: All Settings in config.py
**Date:** 2026-02-27
**Decision:** All tunable values (weights, limits, model names, Redis URL, etc.) live in `backend/app/config.py`. Overridable via `.env`.
**Rationale:** Single place to change behavior. No hardcoded values anywhere in service code.
**Impact:** All services import `from app.config import settings`.
**Who decided:** KC (user preference stated in CLAUDE.md)

---

## Decision 007 — No SQL in Route Handlers
**Date:** 2026-02-27
**Decision:** Route handlers call service functions only. All DB operations are in `services/`.
**Rationale:** Testability, separation of concerns. Services can be unit tested without HTTP layer.
**Impact:** `routes/*.py` are thin HTTP handlers. `services/*.py` contain all business logic.
**Who decided:** Phase 1 design (KC)

---

## Decision 008 — Free Tier: 3 Generations/Month
**Date:** 2026-02-27
**Decision:** FREE_MONTHLY_LIMIT=3. Quota enforced via `usage_tracking` table.
**Rationale:** Enough to demonstrate value. Low enough to control LLM costs. Tracked in DB (not Redis-only) for persistence.
**Impact:** `services/generation.py` checks `usage_tracking` on every generation request.
**Who decided:** KC (stated in project brief)

---

## Decision 009 — Parallel LLM Calls for Generation Speed
**Date:** 2026-02-27
**Decision:** Summary, skills, projects, and all experience bullet generation run in parallel using `asyncio.gather()`.
**Rationale:** Each call is independent. Total time is max(longest_call) rather than sum(all_calls). Reduces generation from ~45s to ~15-20s.
**Impact:** `services/llm.py::generate_resume()` gathers all tasks. Errors are caught per-task with graceful fallback.
**Who decided:** LLM INTEGRATOR agent

---

## Decision 010 — Add `title` Field to MasterResume
**Date:** 2026-02-27
**Decision:** Added `title: Optional[str]` to `MasterResume` model and `ResumeCreate`/`ResumeUpdate` schemas.
**Rationale:** Dashboard needs a human-readable name to display. "Resume #f3a2..." is not useful UX.
**Impact:** New column requires Alembic migration. `ResumeCreate` schema now accepts `title`. `ResumeResponse` includes `title`.
**Who decided:** ARCHITECT agent (gap analysis in EXISTING_STATE.md)
