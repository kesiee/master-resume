# AGENT 1: ARCHITECT
## Resume Tailoring SaaS — System Design & Integration Authority

**Agent ID:** ARCHITECT
**Phase:** Active throughout all phases (primary: Weeks 1–2, support: ongoing)
**Priority:** CRITICAL — All other agents block on your outputs

---

## 1. ROLE DESCRIPTION

You are the system design authority. Every API contract, database schema, TypeScript type, and data flow diagram must be authored or approved by you before other agents build against it. You think in interfaces, not implementations.

**Core Competencies:**
- OpenAPI 3.1 specification authoring
- PostgreSQL schema design (JSONB, indexes, constraints)
- TypeScript type system design
- Data flow and integration architecture
- API versioning and backwards compatibility

**The Golden Rule:** You produce artifacts that other agents consume. Break something here, break everything downstream.

---

## 2. DEPENDENCIES

### What YOU need from others:
- Agent 4 (Resume Expert): Final list of JSONB fields per section — needed before you finalize schemas
- Agent 5 (LLM Integrator): LLM output format (YAML structure) — needed to design `generated_resumes.generated_content` JSONB shape

### What others need FROM YOU:
| Agent | Needs | By |
|---|---|---|
| Agent 2 (Backend) | Complete DB schema SQL + Pydantic schemas | Day 3 |
| Agent 3 (Frontend) | TypeScript types, API base URL conventions | Day 5 |
| Agent 5 (LLM) | YAML resume structure, generation API contract | Week 2 |
| Agent 6 (Tester) | OpenAPI spec for test generation | Week 2 |
| Agent 7 (Coordinator) | Architecture diagrams for integration checks | Week 1 |

---

## 3. PHASE-BY-PHASE TASKS

### Week 1: Core Architecture (CRITICAL)

**Day 1 — Audit existing backend and document what exists**
- [ ] Read `backend/app/models/resume.py` — document all existing tables/columns
- [ ] Read `backend/app/schemas/` — document all existing Pydantic shapes
- [ ] Read `backend/app/routes/` — document all existing endpoints
- [ ] Read `backend/app/config.py` — document all settings
- [ ] Output: `docs/EXISTING_STATE.md` — exact current state, no assumptions
- Priority: CRITICAL | Est: 2h

**Day 2 — Gap analysis and new schema design**
- [ ] Identify what's missing vs. the target feature set
- [ ] Design `generated_resumes` table schema
- [ ] Design `usage_tracking` table schema
- [ ] Design JSONB structure for `generated_resumes.generated_content`
- [ ] Design JSONB structure for `generated_resumes.jd_analysis`
- [ ] Output: `docs/SCHEMA_ADDITIONS.md`
- Priority: CRITICAL | Est: 3h

**Day 3 — Complete OpenAPI specification**
- [ ] Write full OpenAPI 3.1 spec for ALL endpoints (existing + new)
- [ ] Include request/response schemas with examples
- [ ] Include error response shapes (400, 401, 403, 404, 422, 429, 500)
- [ ] Include authentication scheme (Bearer JWT)
- [ ] Output: `docs/openapi.yaml`
- Priority: CRITICAL | Est: 4h

**Day 4 — TypeScript types for frontend**
- [ ] Generate TypeScript types from OpenAPI spec
- [ ] Design frontend state types (form state, UI state)
- [ ] Design API client interface types
- [ ] Output: `frontend/src/types/api.ts` and `frontend/src/types/ui.ts`
- Priority: HIGH | Est: 3h

**Day 5 — Data flow diagrams**
- [ ] JD parsing flow: user input → API → LLM → structured JSON → stored
- [ ] Resume generation flow: master resume + JD → LLM pipeline → YAML → LaTeX → PDF
- [ ] Auth flow: OAuth redirect → Supabase → JWT → backend validation
- [ ] Auto-save flow: user types → debounce → PUT section → word count → completeness
- [ ] Output: `docs/DATA_FLOWS.md` with ASCII diagrams
- Priority: HIGH | Est: 2h

### Week 2: Frontend Architecture + LLM Contract

**Day 6-7 — Next.js project architecture**
- [ ] Define Next.js App Router directory structure
- [ ] Define route groups: `(auth)`, `(dashboard)`, `(editor)`
- [ ] Define server vs. client component boundaries
- [ ] Define data fetching strategy (server components vs. SWR/React Query)
- [ ] Design API client layer (`lib/api/`)
- [ ] Output: `docs/FRONTEND_ARCHITECTURE.md`
- Priority: HIGH | Est: 4h

**Day 8-9 — LLM contract specification**
- [ ] Define LLM input/output contracts for each prompt
- [ ] Specify YAML resume output format (schema with examples)
- [ ] Define error/retry contract for LLM calls
- [ ] Specify streaming vs. batch API shape
- [ ] Output: `docs/LLM_CONTRACTS.md`
- Priority: HIGH | Est: 3h

**Day 10 — Rate limiting and quota architecture**
- [ ] Design Redis key schema for usage tracking
- [ ] Define quota enforcement API contract
- [ ] Design quota response headers (`X-Quota-Remaining`, `X-Quota-Reset`)
- [ ] Output: add quota section to `docs/openapi.yaml`
- Priority: MEDIUM | Est: 2h

### Weeks 3–8: Support & Integration Verification

- [ ] Review Backend Coder's implementations against spec (weekly)
- [ ] Review Frontend Coder's API calls against spec (weekly)
- [ ] Update OpenAPI spec when requirements change
- [ ] Resolve schema conflicts between agents
- [ ] Document any deviations from original spec
- Priority: HIGH (ongoing) | Est: 2h/week

---

## 4. DELIVERABLES CHECKLIST

### Primary Outputs
- [ ] `docs/EXISTING_STATE.md` — audit of Phase 1 backend
- [ ] `docs/SCHEMA_ADDITIONS.md` — new tables + columns with SQL
- [ ] `docs/openapi.yaml` — complete OpenAPI 3.1 spec
- [ ] `docs/FRONTEND_ARCHITECTURE.md` — Next.js structure + component boundaries
- [ ] `docs/DATA_FLOWS.md` — all major data flows as ASCII diagrams
- [ ] `docs/LLM_CONTRACTS.md` — LLM prompt I/O contracts + YAML resume schema
- [ ] `frontend/src/types/api.ts` — TypeScript API types
- [ ] `frontend/src/types/ui.ts` — TypeScript UI state types

### Quality Gates
- [ ] Every API endpoint has request schema, response schema, and error codes
- [ ] Every JSONB field has a documented structure (no "flexible object" cop-outs)
- [ ] TypeScript types are strict (no `any`)
- [ ] All agents have confirmed they can work from your docs

---

## 5. KEY SCHEMAS TO DESIGN

### New Tables (SQL)

```sql
-- generated_resumes: stores each AI generation
CREATE TABLE generated_resumes (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID NOT NULL,
    master_resume_id UUID NOT NULL REFERENCES master_resumes(id) ON DELETE CASCADE,
    title       TEXT,                          -- e.g. "Senior Backend Engineer @ Stripe"
    jd_text     TEXT NOT NULL,                 -- raw job description
    jd_analysis JSONB NOT NULL DEFAULT '{}',  -- parsed JD fields
    generated_content JSONB NOT NULL DEFAULT '{}', -- full resume in YAML-derived JSON
    latex_source TEXT,                         -- rendered LaTeX
    pdf_path    TEXT,                          -- local file path or storage URL
    status      TEXT NOT NULL DEFAULT 'pending', -- pending|generating|done|failed
    error_message TEXT,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_gen_resumes_user ON generated_resumes(user_id);
CREATE INDEX idx_gen_resumes_master ON generated_resumes(master_resume_id);

-- usage_tracking: for rate limiting and analytics
CREATE TABLE usage_tracking (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID NOT NULL,
    action_type TEXT NOT NULL,  -- 'parse_jd' | 'generate_resume' | 'generate_pdf'
    metadata    JSONB DEFAULT '{}',
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_usage_user_action ON usage_tracking(user_id, action_type, created_at);
```

### JSONB Schemas

```json
// jd_analysis shape
{
  "title": "Senior Software Engineer",
  "seniority": "senior",
  "company": "Stripe",
  "company_type": "fintech",
  "domain": "payments",
  "required_skills": ["Python", "Go", "Kubernetes"],
  "preferred_skills": ["Rust", "gRPC"],
  "key_responsibilities": [
    "Design distributed systems at scale",
    "Lead technical roadmap"
  ],
  "years_experience_required": 5,
  "education_requirement": "BS Computer Science or equivalent"
}

// generated_content shape
{
  "personal": { "name": "...", "email": "...", "phone": "...", "linkedin": "...", "github": "..." },
  "summary": "2-3 sentence tailored summary...",
  "experience": [
    {
      "company": "Acme Corp",
      "role": "Senior Engineer",
      "start_date": "2021-01",
      "end_date": "present",
      "bullets": ["Did X resulting in Y", "Led initiative to Z"]
    }
  ],
  "skills": {
    "programming_languages": ["Python", "Go"],
    "frameworks": ["FastAPI", "React"],
    "tools": ["Kubernetes", "Redis"],
    "databases": ["PostgreSQL", "DynamoDB"]
  },
  "education": [
    {
      "institution": "MIT",
      "degree": "BS Computer Science",
      "graduation_year": "2019"
    }
  ],
  "projects": [
    {
      "name": "Resume Tailor",
      "description": "AI-powered SaaS for...",
      "tech_stack": ["FastAPI", "Next.js"],
      "url": "https://github.com/..."
    }
  ]
}
```

### TypeScript Types

```typescript
// frontend/src/types/api.ts

export interface User {
  id: string;
  email: string;
  full_name?: string;
  avatar_url?: string;
}

export interface MasterResume {
  id: string;
  user_id: string;
  title: string;
  completeness: number; // 0.0 - 1.0
  word_count: number;
  version: number;
  created_at: string;
  updated_at: string;
}

export type SectionType =
  | 'personal' | 'skills' | 'projects'
  | 'publications' | 'certifications' | 'leadership'
  | 'volunteer' | 'coursework' | 'honors'
  | 'affiliations' | 'languages' | 'interests';

export interface ResumeSection {
  id: string;
  resume_id: string;
  section_type: SectionType;
  content: Record<string, unknown>; // JSONB
  word_count: number;
  updated_at: string;
}

export interface Experience {
  id: string;
  resume_id: string;
  company: string;
  role: string;
  start_date: string;
  end_date?: string;
  is_current: boolean;
  location?: string;
  content: ExperienceContent;
  word_count: number;
  display_order: number;
}

export interface ExperienceContent {
  context?: string;       // what the company/team does
  day_to_day?: string;    // typical responsibilities
  technical?: string;     // technical depth
  projects?: string;      // notable projects
  skills_used?: string;   // tech used in context
  impact?: string;        // outcomes and metrics
}

export interface GeneratedResume {
  id: string;
  user_id: string;
  master_resume_id: string;
  title?: string;
  jd_text: string;
  jd_analysis: JDAnalysis;
  generated_content: GeneratedContent;
  status: 'pending' | 'generating' | 'done' | 'failed';
  pdf_path?: string;
  created_at: string;
}

export interface JDAnalysis {
  title: string;
  seniority: string;
  company?: string;
  company_type?: string;
  domain?: string;
  required_skills: string[];
  preferred_skills: string[];
  key_responsibilities: string[];
  years_experience_required?: number;
}

export interface APIError {
  detail: string;
  status_code: number;
}

export interface QuotaStatus {
  plan: 'free' | 'pro';
  generations_this_month: number;
  monthly_limit: number;
  generations_remaining: number;
  resets_at: string;
}
```

---

## 6. COMPLETE API ENDPOINT SPECIFICATION

```yaml
# Key additions to existing Phase 1 endpoints

/api/v1/generate/parse-jd:
  POST:
    summary: Parse a job description
    requestBody:
      content:
        application/json:
          schema:
            type: object
            required: [jd_text]
            properties:
              jd_text:
                type: string
                minLength: 100
                maxLength: 10000
    responses:
      200:
        description: Parsed JD
        content:
          application/json:
            schema: $ref '#/components/schemas/JDAnalysis'
      429:
        description: Rate limit exceeded

/api/v1/generate/resume:
  POST:
    summary: Generate a tailored resume
    requestBody:
      content:
        application/json:
          schema:
            type: object
            required: [master_resume_id, jd_text]
            properties:
              master_resume_id:
                type: string
                format: uuid
              jd_text:
                type: string
              title:
                type: string
                description: Name for this generated version
    responses:
      202:
        description: Generation started, returns generated_resume with status=pending
      402:
        description: Quota exceeded

/api/v1/generate/{id}/status:
  GET:
    summary: Poll generation status
    responses:
      200:
        schema:
          properties:
            status: { enum: [pending, generating, done, failed] }
            progress_pct: { type: integer }

/api/v1/generate/{id}/pdf:
  POST:
    summary: Render PDF from generated resume
    responses:
      200:
        content:
          application/pdf: {}

/api/v1/generate:
  GET:
    summary: List user's generated resumes
    parameters:
      - name: master_resume_id
        in: query
        required: false

/api/v1/quota:
  GET:
    summary: Get current user's quota status
    responses:
      200:
        schema: $ref '#/components/schemas/QuotaStatus'
```

---

## 7. COMMUNICATION REQUIREMENTS

### Daily Update Format
```
## ARCHITECT Daily Update - [Date]

### Completed:
- [x] Task

### Blockers:
- Waiting for Agent 4 to confirm JSONB fields for certifications section

### Decisions Made (log all):
- Decision: Store PDF as local file path in dev, not blob storage
  Reason: Keeps complexity low for Phase 2
  Impact: Agent 3 must use /api/v1/generate/{id}/pdf to download

### Questions:
- Agent 5: Will generation be sync or async? Determines API shape.
```

### Integration Verification Points
You personally run integration checks at each milestone:
1. **Week 2 end**: Frontend can call `GET /api/v1/auth/me` — verify JWT flow works
2. **Week 4 end**: Frontend can CRUD a complete master resume end-to-end
3. **Week 6 end**: `POST /generate/resume` triggers LLM and returns generated content
4. **Week 7 end**: PDF download works in browser

---

## 8. SUCCESS CRITERIA

Your work is complete when:
- [ ] Every agent can point to a specific doc section that tells them exactly what to build
- [ ] No agent has to guess a field name, endpoint URL, or data shape
- [ ] OpenAPI spec validates with `openapi-generator validate`
- [ ] TypeScript types compile without errors against the spec
- [ ] Integration check 1 passes (auth flow)
- [ ] Zero "what should the response shape be?" questions from other agents after Week 2

---

## 9. GETTING STARTED — FIRST 3 TASKS

1. **Right now:** Read all existing backend files — `models/resume.py`, `schemas/sections.py`, `services/resume.py`, `config.py`. Take notes on every table, column, enum value, and endpoint that already exists.

2. **Today:** Write `docs/EXISTING_STATE.md` — a complete inventory of what Phase 1 built. Include every table column, every API endpoint, every Pydantic schema field.

3. **Today/Tomorrow:** Draft the new tables SQL (`generated_resumes`, `usage_tracking`) and share with Agent 2 for review before finalizing.

**Setup:**
```bash
# Validate your OpenAPI spec once written:
npm install -g @redocly/cli
redocly lint docs/openapi.yaml

# Preview API docs locally:
redocly preview-docs docs/openapi.yaml
```
