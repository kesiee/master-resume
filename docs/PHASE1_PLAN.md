# Phase 1 Development Plan — Resume Tailoring SaaS

**Project:** Resume Tailoring SaaS (Backend Foundation)
**Phase:** 1 — Backend Core + Auth + Master Resume Input
**Timeline:** 3–4 Weeks
**Date:** February 2026

---

## Overview & Goals

### What we're building
- User authentication and authorization (Supabase Auth)
- Master resume data storage with JSONB
- RESTful CRUD APIs for all resume sections
- Input validation and structured error handling
- Simple frontend login page
- Foundation for future LLM integration

### What is NOT in Phase 1
- LLM resume generation
- PDF rendering / LaTeX templates
- Payment processing
- Job description parsing
- Full frontend UI (only login)

### Phase 1 Success Criteria
- [ ] Working auth (signup, login, logout via Supabase)
- [ ] PostgreSQL database with full master resume schema
- [ ] RESTful API for all resume CRUD operations
- [ ] Auto-generated API docs at `/docs`
- [ ] Validation and error handling
- [ ] Deployed to staging (Railway / Render)
- [ ] Tested via Postman
- [ ] Own master resume stored in the system
- [ ] >80% test coverage

---

## Technology Stack

| Layer | Choice | Reason |
|---|---|---|
| Framework | FastAPI (Python 3.11+) | Async, auto-docs, Pydantic built-in |
| Database | PostgreSQL via Supabase | JSONB, free tier, reliable |
| ORM | SQLModel + Alembic | Clean, FastAPI-native |
| Auth | Supabase Auth | Free, handles JWTs/refresh/email verification |
| Validation | Pydantic v2 | FastAPI native |
| Testing | pytest + httpx | Standard, async-friendly |
| Rate Limiting | slowapi | FastAPI-compatible |

---

## Database Schema

### Managed by Supabase
```
auth.users
├─ id (UUID, primary key)
├─ email (unique)
└─ created_at
```

### Our Tables

```
master_resumes
├─ id (UUID, PK)
├─ user_id (UUID, FK → auth.users.id)
├─ completeness (float, 0.0–1.0)
├─ version (int, default 1)
├─ created_at
└─ updated_at

resume_sections          ← personal, skills, projects, certs, etc.
├─ id (UUID, PK)
├─ resume_id (UUID, FK)
├─ section_type (str, enum)
├─ content (JSONB)
├─ word_count (int)
├─ created_at
└─ updated_at

experiences              ← structured work history
├─ id (UUID, PK)
├─ resume_id (UUID, FK)
├─ company (str)
├─ role (str)
├─ employment_type (str)
├─ location (JSONB)
├─ start_date (date)
├─ end_date (date, nullable)
├─ is_current (bool)
├─ content (JSONB)      ← rich prose context
├─ word_count (int)
├─ sort_order (int)
├─ created_at
└─ updated_at

education
├─ id (UUID, PK)
├─ resume_id (UUID, FK)
├─ institution (str)
├─ degree (str)
├─ field_of_study (str)
├─ start_date (date)
├─ end_date (date, nullable)
├─ gpa (float, nullable)
├─ content (JSONB)
├─ sort_order (int)
├─ created_at
└─ updated_at
```

### JSONB Content Structures

**personal section:**
```json
{
  "full_name": "KC Smith",
  "preferred_name": "KC",
  "email": "kc@example.com",
  "phone": "+1-555-555-5555",
  "location": { "city": "Atlanta", "state": "GA", "country": "US" },
  "links": { "linkedin": "...", "github": "...", "portfolio": "..." }
}
```

**experience content:**
```json
{
  "context": "Company was a Series A startup...",
  "day_to_day": "My typical day involved 60% data work...",
  "technical": "Built pipelines using Python, XGBoost...",
  "projects": "Major project: 4-stage forecasting...",
  "skills_developed": "Learned to handle messy data...",
  "impact": "Reduced error by 18%, saved $200K..."
}
```

**skills section:**
```json
{
  "programming_languages": [
    { "name": "Python", "proficiency": "expert", "years": 5, "context": "..." }
  ],
  "frameworks": [],
  "tools": [],
  "domain_skills": [],
  "soft_skills": {}
}
```

> **Note:** No `summary` section — it is generated on-demand via LLM in Phase 3 from the full resume context.

---

## Section Types & Completeness Weights

| Section | Weight | Notes |
|---|---|---|
| personal | 5% | Required |
| experience | 35% | Most important |
| education | 10% | Required |
| skills | 20% | Important for JD matching |
| projects | 10% | Optional |
| publications | 5% | Optional |
| certifications | 5% | Optional |
| leadership | 3% | Optional |
| volunteer | 2% | Optional |
| languages | 2% | Optional |
| interests | 1% | Optional |
| coursework | 1% | Optional |
| honors | 1% | Optional |
| **Total** | **100%** | |

> Summary section weight redistributed to experience (+5%) and skills (+5%).

---

## API Endpoints

**Base URL:** `/api/v1`

```
GET    /health

# Auth (proxied to Supabase)
POST   /auth/signup
POST   /auth/login
POST   /auth/logout
POST   /auth/refresh
GET    /auth/me

# Master Resumes
GET    /resumes
POST   /resumes
GET    /resumes/{id}
PUT    /resumes/{id}
DELETE /resumes/{id}

# Sections (personal, skills, projects, etc.)
GET    /resumes/{id}/sections
GET    /resumes/{id}/sections/{section_type}
POST   /resumes/{id}/sections
PUT    /resumes/{id}/sections/{section_type}
DELETE /resumes/{id}/sections/{section_type}

# Experiences
GET    /resumes/{id}/experiences
POST   /resumes/{id}/experiences
GET    /resumes/{id}/experiences/{exp_id}
PUT    /resumes/{id}/experiences/{exp_id}
DELETE /resumes/{id}/experiences/{exp_id}

# Education
GET    /resumes/{id}/education
POST   /resumes/{id}/education
GET    /resumes/{id}/education/{edu_id}
PUT    /resumes/{id}/education/{edu_id}
DELETE /resumes/{id}/education/{edu_id}
```

---

## Authentication Flow

1. User signs up/logs in via frontend (Supabase JS client)
2. Supabase returns JWT access token + refresh token
3. Frontend stores tokens (memory or httpOnly cookie)
4. Every API request includes `Authorization: Bearer {token}`
5. Backend validates JWT via `supabase.auth.get_user(token)`
6. Extracts `user_id`, uses it to scope all DB queries

---

## Week-by-Week Breakdown

### Week 1: Setup & Database
- [x] Directory structure and project scaffolding
- [x] Config and environment variables
- [x] SQLModel models defined
- [ ] Supabase project created (free tier)
- [ ] `.env` file filled in with actual credentials
- [ ] `alembic upgrade head` — create tables
- [ ] Basic FastAPI app running (`uvicorn`)
- [ ] Health endpoint returns 200

### Week 2: Authentication
- [ ] Supabase Auth integration in middleware
- [ ] Auth endpoints (signup, login, logout, me)
- [ ] Test all auth flows with Postman
- [ ] Rate limiting active

### Week 3: Resume CRUD (Part 1)
- [ ] `POST /resumes` — create resume
- [ ] `GET /resumes`, `GET /resumes/{id}` — read
- [ ] Section management endpoints
- [ ] Word count auto-calculation
- [ ] Completeness auto-calculation

### Week 4: Resume CRUD (Part 2) + Testing
- [ ] Experience endpoints fully tested
- [ ] Education endpoints fully tested
- [ ] pytest suite with >80% coverage
- [ ] API documentation polished
- [ ] Your own master resume stored in system
- [ ] Deployed to staging

---

## Deployment

### Local Development
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

### Staging (Railway)
1. Connect GitHub repo
2. Set environment variables (see `.env.example`)
3. `railway up`
4. Run migrations: `railway run alembic upgrade head`

### Environment Variables
See `backend/.env.example` for all required variables.

---

## Resources

- FastAPI: https://fastapi.tiangolo.com
- SQLModel: https://sqlmodel.tiangolo.com
- Supabase Python: https://supabase.com/docs/reference/python
- Supabase JS: https://supabase.com/docs/reference/javascript
- Alembic: https://alembic.sqlalchemy.org
