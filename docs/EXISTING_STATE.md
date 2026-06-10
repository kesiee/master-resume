# Existing State — Phase 1 Backend Audit

## Database Models (`backend/app/models/resume.py`)

### Table: `master_resumes`
| Column | Type | Notes |
|---|---|---|
| id | UUID | PK, default gen |
| user_id | UUID | indexed, not null |
| completeness | float | 0.0–1.0, default 0.0 |
| version | int | default 1 |
| created_at | datetime | utcnow |
| updated_at | datetime | utcnow |

Relationships: sections (cascade delete), experiences (cascade delete), education_entries (cascade delete)

### Table: `resume_sections`
| Column | Type | Notes |
|---|---|---|
| id | UUID | PK |
| resume_id | UUID | FK master_resumes.id, indexed |
| section_type | str | indexed, unique per resume |
| content | JSON | flexible JSONB |
| word_count | int | default 0 |
| created_at | datetime | |
| updated_at | datetime | |

Unique constraint: (resume_id, section_type)

### Table: `experiences`
| Column | Type | Notes |
|---|---|---|
| id | UUID | PK |
| resume_id | UUID | FK master_resumes.id, indexed |
| company | str | not null |
| role | str | not null |
| employment_type | str | full-time/part-time/contract/freelance/internship |
| location | JSON | {city, state, country, remote} |
| start_date | date | not null |
| end_date | date | nullable |
| is_current | bool | default false |
| content | JSON | {context, day_to_day, technical, projects, skills_used, impact} |
| word_count | int | |
| sort_order | int | default 0 |
| created_at | datetime | |
| updated_at | datetime | |

### Table: `education`
| Column | Type | Notes |
|---|---|---|
| id | UUID | PK |
| resume_id | UUID | FK master_resumes.id, indexed |
| institution | str | not null |
| degree | str | not null |
| field_of_study | str | not null |
| start_date | date | not null |
| end_date | date | nullable |
| gpa | float | 0.0–4.0, nullable |
| content | JSON | {context, thesis_or_capstone, relevant_coursework, achievements} |
| sort_order | int | |
| created_at | datetime | |
| updated_at | datetime | |

---

## Pydantic Schemas

### `schemas/resume.py`
- `ResumeCreate` — (currently empty, resume created with just user_id)
- `ResumeUpdate` — optional title (note: title not in model yet)
- `ResumeResponse` — id, user_id, completeness, version, created_at, updated_at

### `schemas/sections.py`
- `SectionType` (enum): personal, skills, projects, publications, certifications, leadership, volunteer, coursework, honors, affiliations, languages, interests
- `SectionCreate` — section_type, content dict
- `SectionUpdate` — content dict
- `SectionResponse` — full section fields
- `ExperienceCreate` — company, role, employment_type, location, start_date, end_date, is_current, content, sort_order
- `ExperienceUpdate` — all optional
- `ExperienceResponse` — full fields
- `EducationCreate` — institution, degree, field_of_study, start_date, end_date, gpa, content, sort_order
- `EducationUpdate` — all optional
- `EducationResponse` — full fields

---

## API Endpoints

### Auth (`/api/v1/auth/`)
- `GET /api/v1/auth/me` — returns current user from Supabase JWT

### Resumes (`/api/v1/resumes/`)
- `POST /api/v1/resumes` → 201 — create master resume
- `GET /api/v1/resumes` → list user's resumes
- `GET /api/v1/resumes/{id}` → single resume
- `PUT /api/v1/resumes/{id}` → update resume metadata
- `DELETE /api/v1/resumes/{id}` → delete resume (cascade)

### Sections (`/api/v1/resumes/{id}/sections/`)
- `GET /api/v1/resumes/{id}/sections` → list all sections
- `POST /api/v1/resumes/{id}/sections` → create section (409 if type exists)
- `GET /api/v1/resumes/{id}/sections/{type}` → get single section
- `PUT /api/v1/resumes/{id}/sections/{type}` → upsert section
- `DELETE /api/v1/resumes/{id}/sections/{type}` → delete section

### Experiences (`/api/v1/resumes/{id}/experiences/`)
- `GET /api/v1/resumes/{id}/experiences` → list
- `POST /api/v1/resumes/{id}/experiences` → create (201)
- `GET /api/v1/resumes/{id}/experiences/{exp_id}` → single
- `PUT /api/v1/resumes/{id}/experiences/{exp_id}` → update
- `DELETE /api/v1/resumes/{id}/experiences/{exp_id}` → delete

### Education (`/api/v1/resumes/{id}/education/`)
- `GET /api/v1/resumes/{id}/education` → list
- `POST /api/v1/resumes/{id}/education` → create (201)
- `GET /api/v1/resumes/{id}/education/{edu_id}` → single
- `PUT /api/v1/resumes/{id}/education/{edu_id}` → update
- `DELETE /api/v1/resumes/{id}/education/{edu_id}` → delete

---

## Configuration (`config.py`)

Already configured:
- DATABASE_URL (required env var)
- SUPABASE_URL, SUPABASE_ANON_KEY, SUPABASE_SERVICE_KEY
- CORS_ORIGINS: localhost:3000, :5500
- GROQ_API_KEY, GROQ_BASE_URL, LLM_MODEL_PRIMARY, LLM_MODEL_FAST, LLM_TIMEOUT_SECONDS
- REDIS_URL
- PDF_OUTPUT_DIR, TECTONIC_PATH
- FREE_MONTHLY_LIMIT=3, PRO_WEEKLY_LIMIT=25, PRO_MONTHLY_LIMIT=100
- RATE_LIMIT_PER_MINUTE=60
- COMPLETENESS_WEIGHTS dict
- OPTIMAL_WORDS dict

---

## Tests

- `tests/conftest.py` — SQLite in-memory engine, mocked auth returning TEST_USER
- `tests/test_resumes.py` — resume CRUD tests
- `tests/test_sections.py` — section CRUD tests
- `tests/test_experiences.py` — experience CRUD tests

---

## What Is Missing (Gap Analysis)

1. `models/resume.py` — missing `GeneratedResume` and `UsageTracking` tables
2. `services/generation.py` — does not exist
3. `services/llm.py` — does not exist
4. `services/prompts.py` — does not exist
5. `services/latex_template.py` — does not exist
6. `services/pdf.py` — does not exist
7. `routes/generate.py` — does not exist
8. `core/redis.py` — does not exist
9. Alembic migration for new tables — not yet created
10. Frontend Next.js app — not yet created
11. `MasterResume` model has no `title` field (resume title missing)
12. `services/resume.py` missing `get_full_resume()` function needed by generation pipeline
