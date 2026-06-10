# Architecture Overview

## System Architecture (Phase 1)

```
┌─────────────────────────────────────────────────────────┐
│                     Client Layer                         │
│  frontend/index.html  ←→  Supabase JS (auth only)       │
│       ↓ (JWT Bearer token)                               │
└─────────────────────┬───────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────┐
│                   FastAPI Backend                         │
│                                                           │
│  app/main.py          ← CORS, rate limit, router mount   │
│  app/config.py        ← All settings (single source)     │
│                                                           │
│  app/core/auth.py     ← JWT validation via Supabase      │
│  app/core/database.py ← SQLModel engine + get_session    │
│                                                           │
│  app/routes/          ← HTTP handlers (thin layer)       │
│    auth.py            ← Proxy to Supabase Auth           │
│    resumes.py         ← Master resume CRUD               │
│    sections.py        ← Section CRUD                     │
│    experiences.py     ← Experience CRUD                  │
│    education.py       ← Education CRUD                   │
│                                                           │
│  app/services/        ← Business logic                   │
│    resume.py          ← DB operations, ownership checks  │
│    utils.py           ← word_count(), completeness()     │
│                                                           │
│  app/models/resume.py ← SQLModel DB models (source of truth)│
│  app/schemas/         ← Pydantic request/response shapes │
│    resume.py          ← Resume create/update/response    │
│    sections.py        ← Section-specific schemas         │
└─────────────────────┬───────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────┐
│                    Supabase                               │
│  auth.users           ← Managed by Supabase Auth         │
│  public.master_resumes                                    │
│  public.resume_sections  (JSONB content)                 │
│  public.experiences      (JSONB content)                 │
│  public.education        (JSONB content)                 │
└─────────────────────────────────────────────────────────┘
```

---

## Key Design Decisions

### 1. No Summary Section
Summary is generated on-demand by the LLM (Phase 3) using the full resume context. Storing a static summary would lead to staleness and inconsistency. The `summary` section type is excluded from `SectionType` enum and completeness weights.

### 2. Two-table Experience/Education Strategy
- `resume_sections` → flat sections (personal, skills, projects, etc.)
- `experiences` table → structured work entries with individual ordering
- `education` table → structured education entries

This allows querying individual experiences by date range, company, etc. while keeping flexible JSONB prose content.

### 3. JSONB for Content
All content is stored as JSONB, not normalized columns. This:
- Allows users to add custom fields without schema changes
- Keeps rich prose (context, day-to-day, technical, impact) together
- Enables flexible LLM prompting (pass the whole JSON blob)
- Still queryable via PostgreSQL JSONB operators

### 4. Supabase Auth (Not DIY)
JWT validation is delegated to Supabase. Our middleware calls `supabase.auth.get_user(token)` — we never touch passwords or token signing. The service key is used server-side only.

### 5. Completeness is Calculated, Not Stored Permanently
`master_resumes.completeness` is updated on every section write. It's the sum of weighted section scores, where score = `min(word_count / optimal_words, 1.0) * weight`. This incentivizes rich prose content.

### 6. Config-First Design
All tunable values (completeness weights, optimal word counts, CORS origins, rate limits) live in `app/config.py` backed by `.env`. Changing behavior requires only an env var change, not code changes.

---

## Request Lifecycle

```
1. Client sends: POST /api/v1/resumes/
   Authorization: Bearer <supabase_jwt>

2. FastAPI middleware (slowapi) → rate limit check

3. Route handler calls Depends(get_current_user)
   → auth.py: supabase_admin.auth.get_user(token)
   → returns: User(id="uuid", email="...")

4. Route handler calls Depends(get_session)
   → database.py: yields SQLModel Session

5. Route handler calls service function:
   resume_service.create_resume(session, user_id, data)

6. Service:
   a. Creates MasterResume(user_id=user_id)
   b. Optionally creates ResumeSection(s)
   c. Calls update_completeness(resume, session)
   d. Commits session
   e. Returns ORM object

7. Route handler returns Pydantic response schema
   FastAPI serializes to JSON
```

---

## Data Flow: Word Count & Completeness

```
User POSTs section content (JSONB dict)
    ↓
utils.calculate_word_count(content: dict) → int
    ↓ (recursively counts all string values)
section.word_count = count
    ↓
utils.calculate_completeness(resume, sections, experiences, education)
    ↓
For each section_type in COMPLETENESS_WEIGHTS:
    score = min(word_count / OPTIMAL_WORDS[section_type], 1.0)
    filled += weight * score
completeness = filled / 100.0
    ↓
resume.completeness = completeness
resume.updated_at = now()
session.commit()
```

---

## File Responsibilities

| File | Responsibility |
|---|---|
| `app/config.py` | Single source of truth for all settings |
| `app/main.py` | App factory: middleware, routers, startup |
| `app/core/auth.py` | `get_current_user` FastAPI dependency |
| `app/core/database.py` | Engine creation, `get_session` dependency |
| `app/models/resume.py` | SQLModel table definitions (DB source of truth) |
| `app/schemas/resume.py` | Pydantic Create/Update/Response schemas |
| `app/schemas/sections.py` | Section-specific Pydantic schemas |
| `app/services/utils.py` | `calculate_word_count`, `calculate_completeness` |
| `app/services/resume.py` | All DB operations (no SQL in routes) |
| `app/routes/*.py` | HTTP request/response handling only |
| `frontend/js/config.js` | Supabase URL + anon key (easy to change) |
| `frontend/js/auth.js` | Login/signup/logout UI logic |
| `alembic/env.py` | Migration runner — imports all models |

---

## Phase Roadmap

| Phase | Focus | ETA |
|---|---|---|
| **1 (current)** | Backend API + Auth + Simple Login | Weeks 1–4 |
| 2 | Next.js Frontend + Resume Editor | Weeks 5–7 |
| 3 | LLM Integration + JD Parsing | Weeks 8–10 |
| 4 | PDF Generation (LaTeX) | Week 11 |
| 5 | Polish + Stripe + Launch | Week 12 |

---

## Security Notes

- `SUPABASE_SERVICE_KEY` is used server-side only — never exposed to frontend
- `SUPABASE_ANON_KEY` is safe for client-side (Supabase RLS controls access)
- All user data queries are scoped by `user_id` from the validated JWT
- Rate limiting (slowapi) on all endpoints: default 60 req/min
- CORS origins are explicit (not `*`) in production
