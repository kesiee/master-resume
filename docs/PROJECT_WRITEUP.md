# Resume Tailoring SaaS — Project Writeup

## What it is

A platform that turns a single richly-written **master career knowledge base** into
infinitely many job-tailored resumes. Instead of maintaining ten resume variants by
hand, a user writes their full career story once — in prose, with all the context
and metrics that would normally be cut for space — and the system uses an LLM to
extract, rank, and rephrase the most relevant pieces for any given job description.
The output is a clean, ATS-friendly PDF generated from LaTeX templates.

## Why it's structured this way

The product splits cleanly into a content layer (the master resume), a
transformation layer (LLM-driven tailoring), and a rendering layer (LaTeX → PDF).
Each is independently testable and replaceable, which matters because the LLM
boundary is the most volatile part of the system. Today it's Groq + Anthropic;
tomorrow it might be something else, and the rest of the code shouldn't care.

The master resume itself is deliberately **prose-first, not bullet-first**. Bullets
discard the *why* of an achievement, but the *why* is exactly what the LLM needs to
decide whether a piece of experience is relevant to a given JD. Compression happens
on the way out, not on the way in.

## Architecture choices

**Backend:** FastAPI + SQLModel + PostgreSQL (via Supabase). SQLModel because it
unifies Pydantic validation and SQLAlchemy ORM into one declaration, which keeps
the schema, the wire format, and the database aligned without duplication. Auth is
Supabase JWT-only — the backend never sees a password.

**Storage strategy is hybrid by design.** Long-tail flexible sections (skills,
projects, publications, languages, interests) live as JSONB blobs in a single
`resume_sections` table because their shape varies and we want cheap reads.
Ordered, queryable structures (experiences, education) get their own first-class
tables because we'll filter, sort, and join on their fields.

**Completeness is computed, not stored as truth.** Every section write triggers a
recalculation against weights centralized in `config.py`. This makes the
completeness score a derived view of the data — it can never drift from reality,
and tweaking weights is a one-line change.

**Frontend:** Next.js 14 App Router + TanStack Query for server state + Zustand for
the tiny slice of UI state that needs to be global (auth user, toasts). Auto-save
uses a 1.5s debounce with explicit `idle | saving | saved | error` status surfaced
in the UI, because silent auto-save is a trust killer.

## What's done

**Phase 1** (backend + auth + login): complete. Full CRUD over resumes, sections,
experiences, education, with ownership enforcement in the service layer and a
pytest suite that runs against in-memory SQLite with mocked Supabase auth.
**Phase 2** (Next.js editor): complete as of late February 2026 — dashboard,
section-by-section editor, completeness bar, auto-save indicator, and a generation
flow with a polling status view.

## What's next

**Phase 3** is the interesting one: real LLM-driven tailoring. The scaffolding is
already in `services/generation.py`, `services/llm.py`, and `services/prompts.py`.
**Phase 4** wires up the LaTeX template renderer to produce final PDFs.
**Phase 5** adds Stripe and ships.

## Engineering principles being followed

Config in one place (`backend/app/config.py`). Auth checks at the service layer,
not the route layer. No summary section in the schema — summaries are LLM output,
not user input. Tests don't depend on external services. The whole thing is meant
to be cloneable, runnable, and shippable as a one-person operation.
