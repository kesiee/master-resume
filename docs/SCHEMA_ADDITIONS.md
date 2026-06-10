# Schema Additions — New Tables for Phase 2+

## New Tables SQL

```sql
-- generated_resumes: stores each AI-generated resume version
CREATE TABLE generated_resumes (
    id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id           UUID NOT NULL,
    master_resume_id  UUID NOT NULL REFERENCES master_resumes(id) ON DELETE CASCADE,
    title             TEXT,
    jd_text           TEXT NOT NULL,
    jd_analysis       JSONB NOT NULL DEFAULT '{}',
    generated_content JSONB NOT NULL DEFAULT '{}',
    latex_source      TEXT,
    pdf_path          TEXT,
    status            TEXT NOT NULL DEFAULT 'pending',
    error_message     TEXT,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_gen_resumes_user   ON generated_resumes(user_id);
CREATE INDEX idx_gen_resumes_master ON generated_resumes(master_resume_id);

-- usage_tracking: records each quota-consuming action
CREATE TABLE usage_tracking (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID NOT NULL,
    action_type TEXT NOT NULL,
    metadata    JSONB DEFAULT '{}',
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_usage_user_action ON usage_tracking(user_id, action_type, created_at);
```

---

## Also Required: Add `title` to `master_resumes`

```sql
ALTER TABLE master_resumes ADD COLUMN title TEXT;
```

The MasterResume model currently has no title. The frontend needs this to display in the dashboard list.

---

## JSONB Field Schemas

### `jd_analysis` shape
```json
{
  "title": "Senior Software Engineer",
  "seniority": "senior",
  "company": "Stripe",
  "company_type": "fintech",
  "domain": "payments",
  "required_skills": ["Python", "Go", "PostgreSQL"],
  "preferred_skills": ["Rust", "gRPC"],
  "key_responsibilities": [
    "Design distributed payment systems at scale",
    "Lead technical roadmap discussions"
  ],
  "years_experience_required": 5,
  "education_requirement": "BS Computer Science or equivalent"
}
```

### `generated_content` shape
```json
{
  "personal": {
    "name": "Alex Chen",
    "email": "alex@example.com",
    "phone": "+1-555-0100",
    "location": "San Francisco, CA",
    "linkedin": "linkedin.com/in/alexchen",
    "github": "github.com/alexchen"
  },
  "summary": "Senior backend engineer with 6 years building payment infrastructure...",
  "experience": [
    {
      "company": "Stripe",
      "role": "Senior Software Engineer",
      "start_date": "2021-01",
      "end_date": null,
      "is_current": true,
      "location": "San Francisco, CA",
      "bullets": [
        "Redesigned idempotency key system using Redis distributed locks...",
        "Led Project Atlas unifying 5 internal payment APIs..."
      ]
    }
  ],
  "skills": {
    "programming_languages": ["Python", "Go"],
    "frameworks": ["FastAPI", "gRPC"],
    "databases": ["PostgreSQL", "Redis"],
    "tools": ["Kubernetes", "Docker"],
    "cloud": ["GCP"]
  },
  "education": [
    {
      "institution": "MIT",
      "degree": "BS Computer Science",
      "field": "Computer Science",
      "graduation_year": "2018"
    }
  ],
  "projects": [
    {
      "name": "PayTrace",
      "description": "Open-source distributed tracing library for payment workflows",
      "tech_stack": ["Python", "gRPC"],
      "url": "github.com/alexchen/paytrace"
    }
  ]
}
```

### `status` valid values
- `pending` — created, LLM not started
- `generating` — LLM pipeline in progress
- `done` — generation complete, content available
- `failed` — LLM error, check error_message

### `action_type` valid values for `usage_tracking`
- `parse_jd` — JD parsing call
- `generate_resume` — full resume generation
- `generate_pdf` — PDF render request
