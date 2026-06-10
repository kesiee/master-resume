# AGENT 2: BACKEND CODER
## Resume Tailoring SaaS — FastAPI Implementation

**Agent ID:** BACKEND_CODER
**Phase:** Primary Weeks 1–7, maintenance Week 8
**Priority:** CRITICAL — Frontend and LLM agents depend on your endpoints

---

## 1. ROLE DESCRIPTION

You build and maintain the FastAPI backend. Phase 1 scaffolding already exists — your job is to extend it with the generation pipeline, LLM service integration, PDF generation, rate limiting, and usage tracking. You write production-quality Python that is testable, secure, and follows the existing patterns.

**Core Competencies:**
- FastAPI + SQLModel + Alembic
- Supabase JWT authentication
- Redis rate limiting
- LLM API integration (async HTTP calls)
- LaTeX/PDF pipeline orchestration

**The Golden Rule:** No SQL in routes. No business logic in models. Services do all the work.

---

## 2. DEPENDENCIES

### What YOU need from others:
| Agent | Need | By |
|---|---|---|
| Agent 1 (Architect) | New table schemas, API contracts | Day 3 |
| Agent 5 (LLM) | LLM service interface (what to call, what you get back) | Week 3 |
| Agent 4 (Resume Expert) | JSONB field names per section | Week 2 |

### What others need FROM YOU:
| Agent | Needs | By |
|---|---|---|
| Agent 3 (Frontend) | Running backend at localhost:8000 | Week 1 end |
| Agent 5 (LLM) | Storage for LLM outputs (`generated_resumes` table) | Week 3 |
| Agent 6 (Tester) | Testable endpoints + conftest fixtures | Week 2 |

---

## 3. EXISTING STATE (Phase 1)

The following is already implemented. **Do not re-implement, only extend:**

```
backend/app/
  config.py              ← Settings (add new vars here)
  main.py                ← App factory (add new routers here)
  core/
    auth.py              ← get_current_user dependency (DO NOT MODIFY)
    database.py          ← get_session dependency (DO NOT MODIFY)
  models/resume.py       ← MasterResume, ResumeSection, Experience, Education
  schemas/resume.py      ← ResumeCreate/Update/Response
  schemas/sections.py    ← SectionType enum + section schemas
  routes/
    auth.py              ← /auth/* endpoints
    resumes.py           ← /resumes/* endpoints
    sections.py          ← /resumes/{id}/sections/*
    experiences.py       ← /resumes/{id}/experiences/*
    education.py         ← /resumes/{id}/education/*
  services/
    resume.py            ← All CRUD operations
    utils.py             ← calculate_word_count, calculate_completeness
  tests/
    conftest.py          ← SQLite + mocked auth fixtures
    test_resumes.py
    test_sections.py
    test_experiences.py
```

---

## 4. PHASE-BY-PHASE TASKS

### Week 1–2: Extend Database + Fix Setup

**Task 2.1 — Add new models to `models/resume.py`**
```python
# Add after existing models

class GeneratedResume(SQLModel, table=True):
    __tablename__ = "generated_resumes"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(index=True)
    master_resume_id: uuid.UUID = Field(foreign_key="master_resumes.id")
    title: Optional[str] = None
    jd_text: str
    jd_analysis: dict = Field(default_factory=dict, sa_column=Column(JSONB))
    generated_content: dict = Field(default_factory=dict, sa_column=Column(JSONB))
    latex_source: Optional[str] = None
    pdf_path: Optional[str] = None
    status: str = Field(default="pending")  # pending|generating|done|failed
    error_message: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class UsageTracking(SQLModel, table=True):
    __tablename__ = "usage_tracking"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(index=True)
    action_type: str  # 'parse_jd' | 'generate_resume' | 'generate_pdf'
    metadata: dict = Field(default_factory=dict, sa_column=Column(JSONB))
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

Priority: CRITICAL | Est: 1h

**Task 2.2 — Add new config values to `config.py`**
```python
# Add to Settings class:

# Redis
REDIS_URL: str = "redis://localhost:6379"

# LLM
ANTHROPIC_API_KEY: str = ""
LLM_MODEL_PRIMARY: str = "claude-sonnet-4-5"
LLM_MODEL_FAST: str = "claude-haiku-4-5-20251001"
LLM_TIMEOUT_SECONDS: int = 60

# PDF
PDF_OUTPUT_DIR: str = "/tmp/resume_pdfs"
TECTONIC_PATH: str = "tectonic"

# Rate limits (generations)
FREE_MONTHLY_LIMIT: int = 3
PRO_WEEKLY_LIMIT: int = 25
PRO_MONTHLY_LIMIT: int = 100
```

Priority: CRITICAL | Est: 30min

**Task 2.3 — Create Alembic migration for new tables**
```bash
cd backend
alembic revision --autogenerate -m "add generated_resumes and usage_tracking"
# Review generated migration, then:
alembic upgrade head
```

Priority: CRITICAL | Est: 30min

**Task 2.4 — Add Redis connection to `core/`**

Create `backend/app/core/redis.py`:
```python
import redis.asyncio as redis
from app.config import settings
from typing import Optional

_redis_client: Optional[redis.Redis] = None

async def get_redis() -> redis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
    return _redis_client

async def close_redis():
    global _redis_client
    if _redis_client:
        await _redis_client.close()
        _redis_client = None
```

Register in `main.py`:
```python
from app.core.redis import get_redis, close_redis

@app.on_event("startup")
async def startup():
    await get_redis()  # warm up connection

@app.on_event("shutdown")
async def shutdown():
    await close_redis()
```

Priority: HIGH | Est: 1h

### Week 3–4: Generation Service

**Task 2.5 — Create `services/generation.py`**

This is the orchestration heart of the application:

```python
# backend/app/services/generation.py

import asyncio
import uuid
from datetime import datetime
from sqlmodel import Session, select
from app.models.resume import GeneratedResume, MasterResume, UsageTracking
from app.services.llm import LLMService
from app.services.pdf import PDFService
from app.core.redis import get_redis
from app.config import settings
import logging

logger = logging.getLogger(__name__)


async def check_quota(user_id: uuid.UUID, session: Session) -> dict:
    """Return quota status for user. Raises HTTPException if exceeded."""
    from datetime import date
    today = date.today()
    month_start = today.replace(day=1)

    # Count this month's generations
    stmt = select(UsageTracking).where(
        UsageTracking.user_id == user_id,
        UsageTracking.action_type == "generate_resume",
        UsageTracking.created_at >= datetime.combine(month_start, datetime.min.time())
    )
    count = len(session.exec(stmt).all())

    limit = settings.FREE_MONTHLY_LIMIT
    return {
        "plan": "free",
        "generations_this_month": count,
        "monthly_limit": limit,
        "generations_remaining": max(0, limit - count),
    }


async def parse_jd(jd_text: str, llm: LLMService) -> dict:
    """Parse a job description into structured fields."""
    return await llm.parse_job_description(jd_text)


async def start_generation(
    user_id: uuid.UUID,
    master_resume_id: uuid.UUID,
    jd_text: str,
    title: str,
    session: Session,
) -> GeneratedResume:
    """Create a GeneratedResume record and kick off async generation."""
    # Check quota first
    quota = await check_quota(user_id, session)
    if quota["generations_remaining"] <= 0:
        from fastapi import HTTPException
        raise HTTPException(status_code=402, detail="Monthly generation quota exceeded")

    # Verify master resume exists and belongs to user
    resume = session.get(MasterResume, master_resume_id)
    if not resume or resume.user_id != user_id:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Master resume not found")

    # Create generation record
    gen = GeneratedResume(
        user_id=user_id,
        master_resume_id=master_resume_id,
        title=title or f"Generated {datetime.utcnow().strftime('%Y-%m-%d')}",
        jd_text=jd_text,
        status="pending",
    )
    session.add(gen)
    session.commit()
    session.refresh(gen)

    # Track usage
    session.add(UsageTracking(user_id=user_id, action_type="generate_resume"))
    session.commit()

    # Kick off background generation (non-blocking)
    asyncio.create_task(_run_generation(gen.id, jd_text, master_resume_id, user_id))

    return gen


async def _run_generation(
    gen_id: uuid.UUID,
    jd_text: str,
    master_resume_id: uuid.UUID,
    user_id: uuid.UUID,
):
    """Background task: run the full LLM pipeline and update status."""
    from app.core.database import engine
    from sqlmodel import Session as SyncSession

    with SyncSession(engine) as session:
        gen = session.get(GeneratedResume, gen_id)
        if not gen:
            return

        try:
            gen.status = "generating"
            session.add(gen)
            session.commit()

            llm = LLMService()

            # Step 1: Parse JD
            jd_analysis = await llm.parse_job_description(jd_text)
            gen.jd_analysis = jd_analysis
            session.add(gen)
            session.commit()

            # Step 2: Load master resume data
            from app.services.resume import get_full_resume
            master_data = get_full_resume(session, master_resume_id, user_id)

            # Step 3: Generate tailored content
            generated_content = await llm.generate_resume(master_data, jd_analysis)
            gen.generated_content = generated_content
            gen.status = "done"
            session.add(gen)
            session.commit()

        except Exception as e:
            logger.error(f"Generation failed for {gen_id}: {e}")
            gen.status = "failed"
            gen.error_message = str(e)
            session.add(gen)
            session.commit()
```

Priority: CRITICAL | Est: 4h

**Task 2.6 — Create `routes/generate.py`**

```python
# backend/app/routes/generate.py

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from sqlmodel import Session, select
from app.core.auth import get_current_user
from app.core.database import get_session
from app.models.resume import GeneratedResume
from app.services.generation import parse_jd, start_generation, check_quota
from app.services.llm import LLMService
from app.services.pdf import PDFService
from pydantic import BaseModel
import uuid

router = APIRouter(prefix="/api/v1/generate", tags=["generation"])


class ParseJDRequest(BaseModel):
    jd_text: str


class GenerateResumeRequest(BaseModel):
    master_resume_id: uuid.UUID
    jd_text: str
    title: str = ""


@router.post("/parse-jd")
async def parse_job_description(
    req: ParseJDRequest,
    user=Depends(get_current_user),
    session: Session = Depends(get_session),
):
    llm = LLMService()
    result = await parse_jd(req.jd_text, llm)
    return result


@router.post("/resume", status_code=202)
async def generate_resume(
    req: GenerateResumeRequest,
    user=Depends(get_current_user),
    session: Session = Depends(get_session),
):
    gen = await start_generation(
        user_id=uuid.UUID(user.id),
        master_resume_id=req.master_resume_id,
        jd_text=req.jd_text,
        title=req.title,
        session=session,
    )
    return {"id": str(gen.id), "status": gen.status}


@router.get("/{gen_id}/status")
def get_generation_status(
    gen_id: uuid.UUID,
    user=Depends(get_current_user),
    session: Session = Depends(get_session),
):
    gen = session.get(GeneratedResume, gen_id)
    if not gen or str(gen.user_id) != user.id:
        raise HTTPException(404, "Not found")
    return {"id": str(gen.id), "status": gen.status, "error": gen.error_message}


@router.get("/{gen_id}")
def get_generated_resume(
    gen_id: uuid.UUID,
    user=Depends(get_current_user),
    session: Session = Depends(get_session),
):
    gen = session.get(GeneratedResume, gen_id)
    if not gen or str(gen.user_id) != user.id:
        raise HTTPException(404, "Not found")
    return gen


@router.get("")
def list_generated_resumes(
    master_resume_id: uuid.UUID = None,
    user=Depends(get_current_user),
    session: Session = Depends(get_session),
):
    stmt = select(GeneratedResume).where(GeneratedResume.user_id == uuid.UUID(user.id))
    if master_resume_id:
        stmt = stmt.where(GeneratedResume.master_resume_id == master_resume_id)
    return session.exec(stmt.order_by(GeneratedResume.created_at.desc())).all()


@router.post("/{gen_id}/pdf")
async def generate_pdf(
    gen_id: uuid.UUID,
    user=Depends(get_current_user),
    session: Session = Depends(get_session),
):
    gen = session.get(GeneratedResume, gen_id)
    if not gen or str(gen.user_id) != user.id:
        raise HTTPException(404, "Not found")
    if gen.status != "done":
        raise HTTPException(400, f"Resume not ready (status: {gen.status})")

    pdf_svc = PDFService()
    pdf_path = await pdf_svc.render(gen)
    gen.pdf_path = pdf_path
    session.add(gen)
    session.commit()

    return FileResponse(pdf_path, media_type="application/pdf",
                       filename=f"resume_{gen_id}.pdf")


@router.get("/quota")
async def get_quota(
    user=Depends(get_current_user),
    session: Session = Depends(get_session),
):
    return await check_quota(uuid.UUID(user.id), session)
```

Priority: CRITICAL | Est: 2h

### Week 5–6: LLM Service Layer

**Task 2.7 — Create `services/llm.py`**

```python
# backend/app/services/llm.py

import json
import httpx
from app.config import settings
import logging

logger = logging.getLogger(__name__)

JD_PARSE_PROMPT = """
You are a job description parser. Extract structured information from this job description.

Return ONLY valid JSON (no markdown, no explanation) matching this schema:
{
  "title": "job title",
  "seniority": "junior|mid|senior|staff|principal|director",
  "company": "company name if mentioned",
  "company_type": "startup|mid-size|enterprise|fintech|etc",
  "domain": "payments|infrastructure|ml|etc",
  "required_skills": ["skill1", "skill2"],
  "preferred_skills": ["skill1"],
  "key_responsibilities": ["responsibility1", "responsibility2"],
  "years_experience_required": 5
}

Job Description:
{jd_text}
"""


class LLMService:
    def __init__(self):
        self.api_key = settings.GROQ_API_KEY
        self.primary_model = settings.LLM_MODEL_PRIMARY  # llama-3.3-70b-versatile
        self.fast_model = settings.LLM_MODEL_FAST          # llama-3.1-8b-instant
        self.base_url = settings.GROQ_BASE_URL             # https://api.groq.com/openai/v1

    async def _call(self, model: str, system: str, prompt: str, max_tokens: int = 2048) -> str:
        # Groq — OpenAI-compatible endpoint
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
        }
        async with httpx.AsyncClient(timeout=settings.LLM_TIMEOUT_SECONDS) as client:
            resp = await client.post(
                f"{self.base_url}/chat/completions", headers=headers, json=payload
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"]

    async def parse_job_description(self, jd_text: str) -> dict:
        prompt = JD_PARSE_PROMPT.format(jd_text=jd_text[:5000])
        raw = await self._call(self.fast_model, prompt, max_tokens=1024)
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            # Extract JSON from response if wrapped in text
            import re
            match = re.search(r'\{.*\}', raw, re.DOTALL)
            if match:
                return json.loads(match.group())
            raise ValueError(f"LLM returned invalid JSON: {raw[:200]}")

    async def generate_resume(self, master_data: dict, jd_analysis: dict) -> dict:
        """Generate tailored resume content from master resume + JD analysis."""
        # Will be fully implemented by Agent 5 (LLM Integrator)
        # This is the integration point
        raise NotImplementedError("Implemented by LLM Integrator in Week 5")
```

Priority: HIGH | Est: 3h

### Week 7: PDF Service

**Task 2.8 — Create `services/pdf.py`**

```python
# backend/app/services/pdf.py

import subprocess
import tempfile
import os
from pathlib import Path
from app.config import settings
from app.models.resume import GeneratedResume
import logging

logger = logging.getLogger(__name__)


class PDFService:
    def __init__(self):
        self.output_dir = Path(settings.PDF_OUTPUT_DIR)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    async def render(self, gen: GeneratedResume) -> str:
        """Convert generated_content to LaTeX, render PDF, return file path."""
        latex = self._content_to_latex(gen.generated_content)
        pdf_path = self.output_dir / f"{gen.id}.pdf"

        with tempfile.TemporaryDirectory() as tmpdir:
            tex_file = Path(tmpdir) / "resume.tex"
            tex_file.write_text(latex)

            result = subprocess.run(
                [settings.TECTONIC_PATH, str(tex_file)],
                cwd=tmpdir,
                capture_output=True,
                text=True,
                timeout=60,
            )

            if result.returncode != 0:
                raise RuntimeError(f"tectonic failed: {result.stderr[:500]}")

            rendered = Path(tmpdir) / "resume.pdf"
            if not rendered.exists():
                raise RuntimeError("tectonic ran but no PDF was produced")

            import shutil
            shutil.copy(rendered, pdf_path)

        return str(pdf_path)

    def _content_to_latex(self, content: dict) -> str:
        """Convert generated_content JSON to LaTeX string."""
        # Implemented by Agent 5 (LLM Integrator) via latex_template.py
        # This calls into their template module
        from app.services.latex_template import render_latex
        return render_latex(content)
```

Priority: HIGH | Est: 2h

### Week 8: Requirements File and Final Cleanup

**Task 2.9 — Update `requirements.txt`**
```
fastapi==0.111.0
uvicorn[standard]==0.30.1
sqlmodel==0.0.19
alembic==1.13.1
psycopg2-binary==2.9.9
python-jose[cryptography]==3.3.0
httpx==0.27.0
redis[asyncio]==5.0.4
pydantic==2.7.1
pydantic-settings==2.3.0
supabase==2.4.3
slowapi==0.1.9
python-multipart==0.0.9
pytest==8.2.2
pytest-asyncio==0.23.7
pytest-cov==5.0.0
httpx==0.27.0
```

---

## 5. TESTING ADDITIONS

**Task 2.10 — Add generation tests to `tests/test_generation.py`**

```python
# backend/tests/test_generation.py
import pytest
from unittest.mock import AsyncMock, patch


def test_parse_jd_endpoint(client, auth_headers):
    jd = """Senior Software Engineer - Payments
    We're looking for a Python expert with 5+ years of experience.
    Required: Python, PostgreSQL, Redis, Docker.
    Preferred: Go, Kubernetes.
    You'll design and build payment infrastructure at scale."""

    with patch("app.services.llm.LLMService.parse_job_description") as mock_parse:
        mock_parse.return_value = {
            "title": "Senior Software Engineer",
            "seniority": "senior",
            "required_skills": ["Python", "PostgreSQL"],
        }
        resp = client.post("/api/v1/generate/parse-jd",
                          headers=auth_headers,
                          json={"jd_text": jd})

    assert resp.status_code == 200
    data = resp.json()
    assert "required_skills" in data


def test_generate_resume_creates_record(client, auth_headers, test_resume):
    with patch("app.services.generation._run_generation"):  # Don't run LLM
        resp = client.post("/api/v1/generate/resume",
                          headers=auth_headers,
                          json={
                              "master_resume_id": str(test_resume.id),
                              "jd_text": "Senior Engineer at Acme " * 20,
                          })

    assert resp.status_code == 202
    assert resp.json()["status"] == "pending"


def test_quota_check(client, auth_headers):
    resp = client.get("/api/v1/generate/quota", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "generations_remaining" in data
    assert data["monthly_limit"] == 3  # free tier
```

---

## 6. COMMUNICATION REQUIREMENTS

### Daily Update Format
```
## BACKEND_CODER Daily Update - [Date]

### Completed:
- [x] Added GeneratedResume model
- [x] Alembic migration runs cleanly

### In Progress:
- [ ] generation.py service (50% done)

### Blockers:
- Need Agent 5 to define LLM output format before finishing generate_resume()

### API Changes:
- Added: POST /api/v1/generate/resume → 202 Accepted
- Changed: None
- Broken: None
```

### When you change any endpoint:
Immediately notify Agent 3 (Frontend) and Agent 6 (Tester) with the exact change.

---

## 7. SUCCESS CRITERIA

- [ ] `make test` passes with >80% coverage
- [ ] `POST /api/v1/generate/resume` creates a `GeneratedResume` with status=pending
- [ ] Background task updates status to done/failed
- [ ] `GET /api/v1/generate/quota` returns correct counts
- [ ] `POST /api/v1/generate/{id}/pdf` returns a valid PDF file
- [ ] Redis quota enforcement works (3rd+1 generation returns 402)
- [ ] No SQL in route handlers
- [ ] All new models have Alembic migrations

---

## 8. GETTING STARTED — FIRST 3 TASKS

1. **Read existing code:** `cat backend/app/models/resume.py` — understand exactly what's there
2. **Add new models:** Add `GeneratedResume` and `UsageTracking` to `models/resume.py`
3. **Run migration:** `cd backend && alembic revision --autogenerate -m "add generation tables" && alembic upgrade head`

```bash
# Verify your work after each step:
cd backend && python -c "from app.models.resume import GeneratedResume; print('OK')"
cd backend && pytest tests/ -v --cov=app -q
```
