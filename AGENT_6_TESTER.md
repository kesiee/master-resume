# AGENT 6: TESTER
## Resume Tailoring SaaS — Quality Assurance & Test Suite

**Agent ID:** TESTER
**Phase:** Supporting Weeks 2–8 (heavy: Weeks 6–8)
**Priority:** HIGH — Ensures >80% coverage and catches integration failures

---

## 1. ROLE DESCRIPTION

You write, run, and maintain the complete test suite — backend (pytest), frontend (Jest + React Testing Library), and integration tests. You also own the manual testing checklist and bug tracking. You do NOT wait until the end to write tests — you write them in parallel with each feature.

**Core Competencies:**
- pytest + pytest-asyncio + pytest-cov
- Jest + React Testing Library
- HTTP client testing (httpx, FastAPI TestClient)
- Mock strategies for LLM, database, and auth
- Test fixture design

**The Golden Rule:** A feature isn't done until it has tests. Write tests as features are built, not after.

---

## 2. DEPENDENCIES

### What YOU need from others:
| Agent | Need | By |
|---|---|---|
| Agent 2 (Backend) | Working endpoints to test | Week 2 |
| Agent 3 (Frontend) | Components with `data-testid` attributes | Week 3 |
| Agent 5 (LLM) | Mock LLM responses from `fixtures/llm_responses.py` | Week 4 |
| Agent 1 (Architect) | OpenAPI spec to validate responses against | Week 2 |

### What others need FROM YOU:
| Agent | Needs |
|---|---|
| Agent 7 (Coordinator) | Coverage reports, bug list, test results |
| Agent 2 (Backend) | Bug reports with reproduction steps |
| Agent 3 (Frontend) | Bug reports with screenshots / test output |

---

## 3. TEST DIRECTORY STRUCTURE

```
backend/
  tests/
    conftest.py              ← existing fixtures — extend, don't replace
    fixtures/
      llm_responses.py       ← mock LLM outputs (from Agent 5)
      resume_data.py         ← sample resume JSONB content
    test_resumes.py          ← existing
    test_sections.py         ← existing
    test_experiences.py      ← existing
    test_education.py        ← NEW
    test_generation.py       ← NEW
    test_quota.py            ← NEW
    test_pdf.py              ← NEW
    test_llm_prompts.py      ← NEW
    integration/
      test_full_flow.py      ← end-to-end: create → fill → generate

frontend-next/
  src/
    __tests__/
      components/
        SectionEditor.test.tsx
        ExperienceEditor.test.tsx
        CompletenessBar.test.tsx
        JDInput.test.tsx
        GenerationProgress.test.tsx
      pages/
        LoginPage.test.tsx
        Dashboard.test.tsx
      lib/
        api-client.test.ts
        auto-save.test.ts
```

---

## 4. PHASE-BY-PHASE TASKS

### Week 2: Backend Foundation Tests

**Task 6.1 — Audit existing tests, document gaps**
- [ ] Run `cd backend && pytest tests/ -v --cov=app --cov-report=term-missing`
- [ ] Document which lines/branches are not covered
- [ ] Create `docs/TEST_GAPS.md` with prioritized gap list
- Priority: HIGH | Est: 1h

**Task 6.2 — Extend `conftest.py` with new fixtures**

```python
# backend/tests/conftest.py — additions

import pytest
import uuid
from app.models.resume import GeneratedResume, UsageTracking

@pytest.fixture
def test_experience(session, test_resume):
    """A test experience entry."""
    from app.models.resume import Experience
    from datetime import date
    exp = Experience(
        resume_id=test_resume.id,
        company="Acme Corp",
        role="Senior Engineer",
        start_date=date(2020, 1, 1),
        is_current=True,
        content={
            "context": "B2B SaaS company building analytics platform for enterprise clients.",
            "day_to_day": "Design and implement data pipeline features. Lead code reviews. Oncall rotation.",
            "technical": "Python 3.11, PostgreSQL, Redis, dbt, Airflow. Processing 100M events/day.",
            "projects": "Built real-time data pipeline reducing report generation from 2 hours to 4 seconds. Led migration from monolith to microservices.",
            "skills_used": "Python for all backend services. PostgreSQL for OLTP. Redis for caching and job queues.",
            "impact": "Pipeline project reduced customer churn by 15%. Microservices migration enabled 10x scaling.",
        },
        word_count=120,
        display_order=0,
    )
    session.add(exp)
    session.commit()
    session.refresh(exp)
    return exp

@pytest.fixture
def test_section(session, test_resume):
    """A personal info section."""
    from app.models.resume import ResumeSection
    from app.schemas.sections import SectionType
    sec = ResumeSection(
        resume_id=test_resume.id,
        section_type=SectionType.personal,
        content={
            "name": "Test User",
            "email": "test@example.com",
            "phone": "+1-555-0100",
            "linkedin": "linkedin.com/in/testuser",
        },
        word_count=8,
    )
    session.add(sec)
    session.commit()
    session.refresh(sec)
    return sec

@pytest.fixture
def mock_llm(monkeypatch):
    """Patch LLMService to return mock responses without hitting API."""
    from tests.fixtures.llm_responses import MOCK_JD_ANALYSIS, MOCK_GENERATED_CONTENT
    import asyncio

    class MockLLM:
        async def parse_job_description(self, jd_text): return MOCK_JD_ANALYSIS
        async def generate_resume(self, master, jd): return MOCK_GENERATED_CONTENT
        async def generate_summary(self, jd, master): return MOCK_GENERATED_CONTENT["summary"]
        async def generate_experience_bullets(self, exp, jd, num_bullets=4):
            return MOCK_GENERATED_CONTENT["experience"][0]["bullets"][:num_bullets]
        async def prioritize_skills(self, master, jd): return MOCK_GENERATED_CONTENT["skills"]
        async def select_projects(self, master, jd): return MOCK_GENERATED_CONTENT["projects"]

    monkeypatch.setattr("app.services.generation.LLMService", lambda: MockLLM())
    monkeypatch.setattr("app.routes.generate.LLMService", lambda: MockLLM())
    return MockLLM()
```

Priority: HIGH | Est: 2h

### Week 3: Complete Backend Test Coverage

**Task 6.3 — `test_generation.py`**

```python
# backend/tests/test_generation.py

import pytest
import uuid

class TestParseJD:
    def test_parse_valid_jd(self, client, auth_headers, mock_llm):
        jd = "Senior Python Engineer. Required: Python 3.11, PostgreSQL, Redis. " * 5
        resp = client.post(
            "/api/v1/generate/parse-jd",
            headers=auth_headers,
            json={"jd_text": jd},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "title" in data
        assert "required_skills" in data
        assert isinstance(data["required_skills"], list)

    def test_parse_jd_too_short(self, client, auth_headers):
        resp = client.post(
            "/api/v1/generate/parse-jd",
            headers=auth_headers,
            json={"jd_text": "short"},
        )
        assert resp.status_code == 422  # Pydantic validation

    def test_parse_jd_requires_auth(self, client):
        resp = client.post(
            "/api/v1/generate/parse-jd",
            json={"jd_text": "Senior Engineer. Python required. " * 10},
        )
        assert resp.status_code == 401


class TestGenerateResume:
    def test_generate_creates_pending_record(
        self, client, auth_headers, test_resume, mock_llm
    ):
        resp = client.post(
            "/api/v1/generate/resume",
            headers=auth_headers,
            json={
                "master_resume_id": str(test_resume.id),
                "jd_text": "Senior Python engineer required. " * 10,
                "title": "Test Generation",
            },
        )
        assert resp.status_code == 202
        data = resp.json()
        assert data["status"] == "pending"
        assert "id" in data

    def test_generate_wrong_resume_returns_404(
        self, client, auth_headers, mock_llm
    ):
        resp = client.post(
            "/api/v1/generate/resume",
            headers=auth_headers,
            json={
                "master_resume_id": str(uuid.uuid4()),  # non-existent
                "jd_text": "Senior Python engineer. " * 10,
            },
        )
        assert resp.status_code == 404

    def test_get_generation_status(
        self, client, auth_headers, test_resume, mock_llm, session
    ):
        # Create a generation record
        create_resp = client.post(
            "/api/v1/generate/resume",
            headers=auth_headers,
            json={
                "master_resume_id": str(test_resume.id),
                "jd_text": "Senior engineer. " * 15,
            },
        )
        gen_id = create_resp.json()["id"]

        status_resp = client.get(
            f"/api/v1/generate/{gen_id}/status",
            headers=auth_headers,
        )
        assert status_resp.status_code == 200
        assert "status" in status_resp.json()

    def test_list_generations(
        self, client, auth_headers, test_resume, mock_llm
    ):
        # Create a generation
        client.post(
            "/api/v1/generate/resume",
            headers=auth_headers,
            json={
                "master_resume_id": str(test_resume.id),
                "jd_text": "Engineer needed. " * 15,
            },
        )
        resp = client.get("/api/v1/generate", headers=auth_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)


class TestQuota:
    def test_quota_returns_correct_structure(self, client, auth_headers):
        resp = client.get("/api/v1/generate/quota", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "monthly_limit" in data
        assert "generations_remaining" in data
        assert "generations_this_month" in data

    def test_quota_decrements_on_generation(
        self, client, auth_headers, test_resume, mock_llm
    ):
        before = client.get("/api/v1/generate/quota", headers=auth_headers).json()

        client.post(
            "/api/v1/generate/resume",
            headers=auth_headers,
            json={
                "master_resume_id": str(test_resume.id),
                "jd_text": "Senior engineer. Python. " * 10,
            },
        )

        after = client.get("/api/v1/generate/quota", headers=auth_headers).json()
        assert after["generations_this_month"] == before["generations_this_month"] + 1


class TestPDF:
    def test_pdf_requires_done_status(
        self, client, auth_headers, session, test_resume
    ):
        # Create a generation in pending state
        from app.models.resume import GeneratedResume
        gen = GeneratedResume(
            user_id=test_resume.user_id,
            master_resume_id=test_resume.id,
            jd_text="test jd",
            status="pending",
        )
        session.add(gen)
        session.commit()

        resp = client.post(
            f"/api/v1/generate/{gen.id}/pdf",
            headers=auth_headers,
        )
        assert resp.status_code == 400  # Not ready yet
```

Priority: HIGH | Est: 3h

**Task 6.4 — Integration test: full happy path**

```python
# backend/tests/integration/test_full_flow.py

import pytest

@pytest.mark.integration
class TestFullResumeFlow:
    """
    End-to-end flow without hitting real external services.
    LLM is mocked. Auth is mocked. DB is SQLite.
    """

    def test_create_fill_generate(self, client, auth_headers, mock_llm):
        # 1. Create master resume
        resume_resp = client.post(
            "/api/v1/resumes",
            headers=auth_headers,
            json={"title": "My SWE Resume"},
        )
        assert resume_resp.status_code == 201
        resume_id = resume_resp.json()["id"]

        # 2. Add personal info
        client.put(
            f"/api/v1/resumes/{resume_id}/sections/personal",
            headers=auth_headers,
            json={"content": {
                "name": "Alex Chen",
                "email": "alex@example.com",
                "phone": "+1-555-0100",
            }},
        )

        # 3. Add experience
        exp_resp = client.post(
            f"/api/v1/resumes/{resume_id}/experiences",
            headers=auth_headers,
            json={
                "company": "Stripe",
                "role": "Senior Engineer",
                "start_date": "2021-01-01",
                "is_current": True,
                "content": {
                    "context": "Payments infrastructure at Stripe.",
                    "technical": "Python, Go, PostgreSQL, Redis.",
                    "impact": "Reduced latency by 85%.",
                },
            },
        )
        assert exp_resp.status_code == 201

        # 4. Generate resume
        gen_resp = client.post(
            "/api/v1/generate/resume",
            headers=auth_headers,
            json={
                "master_resume_id": resume_id,
                "jd_text": "Senior Backend Engineer. Python required. PostgreSQL. " * 8,
            },
        )
        assert gen_resp.status_code == 202
        assert gen_resp.json()["status"] == "pending"
```

Priority: HIGH | Est: 2h

### Week 4–5: Frontend Tests

**Task 6.5 — Set up Jest in Next.js project**

```bash
cd frontend-next
npm install -D jest jest-environment-jsdom @testing-library/react @testing-library/jest-dom @testing-library/user-event
npm install -D @types/jest ts-jest
```

```javascript
// frontend-next/jest.config.ts
import type { Config } from 'jest'

const config: Config = {
  testEnvironment: 'jsdom',
  setupFilesAfterFramework: ['<rootDir>/src/__tests__/setup.ts'],
  moduleNameMapper: {
    '^@/(.*)$': '<rootDir>/src/$1',
  },
  transform: {
    '^.+\\.(ts|tsx)$': ['ts-jest', { tsconfig: { jsx: 'react-jsx' } }],
  },
  testMatch: ['**/__tests__/**/*.test.{ts,tsx}'],
}

export default config
```

```typescript
// frontend-next/src/__tests__/setup.ts
import '@testing-library/jest-dom'
```

Priority: HIGH | Est: 1h

**Task 6.6 — Component tests**

```typescript
// frontend-next/src/__tests__/components/SectionEditor.test.tsx
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { SectionEditor } from '@/components/editor/SectionEditor'

describe('SectionEditor', () => {
  const mockOnChange = jest.fn()

  it('renders with label and placeholder', () => {
    render(
      <SectionEditor
        label="Technical Work"
        placeholder="Describe your technical work..."
        initialContent=""
        onChange={mockOnChange}
      />
    )
    expect(screen.getByText('Technical Work')).toBeInTheDocument()
  })

  it('shows word count', async () => {
    render(
      <SectionEditor
        label="Context"
        placeholder="Type here..."
        initialContent="<p>Hello world this is a test</p>"
        onChange={mockOnChange}
        targetWords={100}
      />
    )
    expect(screen.getByText(/\d+ \/ 100 words/)).toBeInTheDocument()
  })

  it('calls onChange when content changes', async () => {
    const user = userEvent.setup()
    render(
      <SectionEditor
        label="Context"
        placeholder="Type here..."
        initialContent=""
        onChange={mockOnChange}
        targetWords={100}
      />
    )
    const editor = screen.getByTestId('editor-context')
    await user.type(editor, 'New content')
    await waitFor(() => expect(mockOnChange).toHaveBeenCalled())
  })
})
```

```typescript
// frontend-next/src/__tests__/components/JDInput.test.tsx
import { render, screen, fireEvent } from '@testing-library/react'
import { JDInput } from '@/components/generate/JDInput'

describe('JDInput', () => {
  it('disables generate button when JD is too short', () => {
    render(<JDInput onGenerate={jest.fn()} isGenerating={false} />)
    const btn = screen.getByTestId('generate-btn')
    expect(btn).toBeDisabled()
  })

  it('enables generate button when JD has 100+ chars', async () => {
    render(<JDInput onGenerate={jest.fn()} isGenerating={false} />)
    const textarea = screen.getByTestId('jd-input')
    fireEvent.change(textarea, { target: { value: 'a'.repeat(101) } })
    const btn = screen.getByTestId('generate-btn')
    expect(btn).not.toBeDisabled()
  })
})
```

Priority: HIGH | Est: 4h

**Task 6.7 — API client tests**

```typescript
// frontend-next/src/__tests__/lib/api-client.test.ts
import { apiGet, apiPost, APIError } from '@/lib/api/client'

// Mock Supabase
jest.mock('@/lib/supabase/client', () => ({
  createClient: () => ({
    auth: {
      getSession: async () => ({
        data: { session: { access_token: 'test-token' } }
      })
    }
  })
}))

// Mock fetch
global.fetch = jest.fn()

describe('apiGet', () => {
  it('adds Authorization header', async () => {
    (global.fetch as jest.Mock).mockResolvedValueOnce({
      ok: true,
      json: async () => ({ id: '123' }),
    })

    await apiGet('/resumes')
    const callArgs = (global.fetch as jest.Mock).mock.calls[0]
    expect(callArgs[1].headers['Authorization']).toBe('Bearer test-token')
  })

  it('throws APIError on 404', async () => {
    (global.fetch as jest.Mock).mockResolvedValueOnce({
      ok: false,
      status: 404,
      json: async () => ({ detail: 'Not found' }),
    })

    await expect(apiGet('/resumes/bad-id')).rejects.toThrow(APIError)
  })
})
```

Priority: HIGH | Est: 2h

### Week 7–8: Coverage Report + Bug Tracking

**Task 6.8 — Generate and interpret coverage report**

```bash
# Backend coverage
cd backend
pytest tests/ -v --cov=app --cov-report=html --cov-report=term-missing
# Open htmlcov/index.html to see line-by-line coverage

# Frontend coverage
cd frontend-next
npm test -- --coverage --watchAll=false
```

**Task 6.9 — Manual testing checklist**

```markdown
# Manual Test Checklist

## Auth
- [ ] Sign in with Google → redirects to /dashboard
- [ ] Sign in with GitHub → redirects to /dashboard
- [ ] Unauthenticated access to /dashboard → redirected to /login
- [ ] Sign out → redirected to /login

## Resume CRUD
- [ ] Create new resume → appears in dashboard list
- [ ] Open resume editor → all sections visible in nav
- [ ] Edit personal info → saves (auto-save status shows "Saved")
- [ ] Edit experience → word count updates in real time
- [ ] Completeness bar increases as sections are filled
- [ ] Delete resume → confirmation prompt → removed from list

## Generation
- [ ] Paste short JD (<100 chars) → Generate button disabled
- [ ] Paste full JD → Generate button enabled
- [ ] Click Generate → shows "Generating..." spinner
- [ ] Wait 30s → generation completes → auto-navigates to preview
- [ ] Preview shows tailored resume content (not blank)
- [ ] PDF download button → PDF file downloaded
- [ ] 4th generation (free tier) → quota exceeded error shown

## Error States
- [ ] Backend offline → frontend shows error toast, not crash
- [ ] LLM timeout → generation status = failed, error shown
- [ ] Invalid token → 401 → redirected to login
```

Priority: HIGH | Est: ongoing

---

## 5. COVERAGE TARGETS

| Module | Target |
|---|---|
| `services/resume.py` | 90% |
| `services/generation.py` | 85% |
| `services/llm.py` | 80% (mocked) |
| `services/pdf.py` | 70% (subprocess hard to test) |
| `routes/*.py` | 85% |
| Frontend components | 75% |
| Frontend API client | 90% |

---

## 6. BUG REPORTING FORMAT

```markdown
## Bug Report: [BUG-XXX] Short Description

**Severity:** Critical / High / Medium / Low
**Reported:** [Date]
**Agent:** TESTER

### Steps to Reproduce
1. Step 1
2. Step 2

### Expected
What should happen

### Actual
What actually happens (include error message/stack trace)

### Reproduction Command
```bash
cd backend && pytest tests/test_generation.py::TestGenerateResume::test_name -v
```

### Assigned To
[Agent responsible]
```

---

## 7. SUCCESS CRITERIA

- [ ] `make test` passes with >80% backend coverage
- [ ] `npm test` passes with >75% frontend coverage
- [ ] All 14 items on manual testing checklist checked
- [ ] Zero critical bugs open
- [ ] Integration test (full flow) passes
- [ ] No test depends on real API calls (all external calls mocked)

---

## 8. GETTING STARTED — FIRST 3 TASKS

1. **Run existing tests:** `cd backend && pytest tests/ -v --cov=app --cov-report=term-missing`
2. **Document coverage gaps** in `docs/TEST_GAPS.md` — which files have <70% coverage?
3. **Write `tests/conftest.py` extensions** — add the `test_experience`, `test_section`, and `mock_llm` fixtures so generation tests have what they need

```bash
# Run specific test file with verbose output
cd backend && pytest tests/test_generation.py -v -s

# Run with coverage for one module
cd backend && pytest tests/ -v --cov=app.services.generation --cov-report=term-missing
```
