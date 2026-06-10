# AGENT 4: RESUME EXPERT
## Resume Tailoring SaaS — Content Structure & Section Authority

**Agent ID:** RESUME_EXPERT
**Phase:** Primary Weeks 1–3, ongoing content consultation
**Priority:** HIGH — LLM prompts and frontend editor depend on your JSONB structures

---

## 1. ROLE DESCRIPTION

You define what goes into every resume section — the fields, the prose guidance, the word count targets, and the LLM writing prompts. You are the subject-matter expert on what makes a resume section rich enough to generate excellent tailored bullets from.

You don't write code. You write:
- JSONB field definitions for each section
- Writing guidance for users
- Example content (2–3 complete resumes)
- LLM system prompt context per section
- Validation rules (min/max words, required fields)

**The Golden Rule:** Every field you define in JSONB must serve LLM generation. If LLM can't use it to write better bullets, it shouldn't be there.

---

## 2. DEPENDENCIES

### What YOU need from others:
- Agent 1 (Architect): Confirmation that your JSONB structures are storable as designed
- Agent 5 (LLM): Feedback on which fields make prompts better vs. noisier

### What others need FROM YOU:
| Agent | Needs | By |
|---|---|---|
| Agent 1 (Architect) | JSONB field names + structure for all 14 sections | Day 4 |
| Agent 2 (Backend) | Optimal word counts per section for `config.py` | Day 4 |
| Agent 3 (Frontend) | Help text, placeholder text, field labels per section | Week 2 |
| Agent 5 (LLM) | Section-by-section context for prompt engineering | Week 3 |

---

## 3. DELIVERABLES

### Primary: Section Definition Files

Create one file per section in `docs/sections/`:

```
docs/sections/
  01_personal.md
  02_experience.md
  03_education.md
  04_skills.md
  05_projects.md
  06_publications.md
  07_certifications.md
  08_leadership.md
  09_volunteer.md
  10_coursework.md
  11_honors.md
  12_affiliations.md
  13_languages.md
  14_interests.md
```

Each file uses the template below. Priority order: 01–05 by end of Week 1, 06–14 by end of Week 2.

### Secondary: Example Resumes

Create in `docs/examples/`:
```
docs/examples/
  example_swe_backend.md      ← Mid-level backend engineer, 4 years exp
  example_ml_engineer.md      ← Senior ML engineer, PhD background
  example_pm_transition.md    ← Career transition: developer → product manager
```

---

## 4. SECTION DEFINITION TEMPLATE

```markdown
# Section: [NAME]

## Purpose
One sentence: what does this section communicate to a recruiter/LLM?

## JSONB Structure
{
  "field_name": "description of what to put here",
  ...
}

## Validation Rules
- Required fields: [list]
- Min total words: [N]
- Target total words: [N]
- Max total words: [N]

## User-Facing Writing Prompt
(The text shown in the editor UI to guide the user)

## LLM Context
(What we tell the LLM about how to use this section)

## Example Content
(A realistic filled-in example)

## Common Mistakes
- Mistake 1
- Mistake 2
```

---

## 5. ALL 14 SECTION DEFINITIONS

### Section 01: Personal Information

**JSONB Structure:**
```json
{
  "name": "Full legal name",
  "email": "Professional email address",
  "phone": "Phone number with country code",
  "location": "City, State (or Remote)",
  "linkedin": "linkedin.com/in/username",
  "github": "github.com/username",
  "portfolio": "yoursite.com (optional)",
  "website": "Any other relevant URL (optional)"
}
```

**Validation:** name, email required. Word count not applicable — structured data.

**User-Facing Writing Prompt:** "Your contact information. Use a professional email. LinkedIn and GitHub are strongly recommended for technical roles."

**LLM Context:** "Personal section provides contact details only. Do not generate prose from this — use as header of LaTeX document."

---

### Section 02: Experience (MOST IMPORTANT)

**JSONB Structure per experience entry:**
```json
{
  "context": "What does the company/team actually do? What product are you part of? (2-4 sentences)",
  "day_to_day": "What are your typical weekly responsibilities? What meetings, reviews, decisions, collaborations? (3-5 sentences)",
  "technical": "What's the technical depth? Languages, systems, architecture, scale (users, requests/sec, data size). (3-5 sentences)",
  "projects": "Describe 2-3 notable projects in detail: what problem, what you built, how it worked, challenges overcome. (5-10 sentences)",
  "skills_used": "List each technology with context: 'Used Python for data pipeline, not just scripting.' (2-4 sentences)",
  "impact": "Quantified outcomes: latency reduced by X%, revenue impact $Y, saved N hours/week. Be specific. (2-4 sentences)"
}
```

**Validation:**
- Required fields: context, day_to_day, technical, impact
- Min words per entry: 150
- Target words per entry: 300–500
- Max words per entry: 800

**User-Facing Writing Prompt:**
```
Write about this role as if briefing a peer interviewer who needs to understand your work deeply.

Context: What does your team/company actually do? (Not just the industry — what specifically?)
Day-to-Day: What does a typical week look like? What decisions do you own?
Technical: What systems? What scale? What architecture patterns?
Projects: Pick 2-3 projects you're proud of. What was the problem, what did you build, what was hard?
Skills: Which tools/languages did you use, and HOW (not just a list)?
Impact: What changed because of your work? Metrics, revenue, reliability, team velocity?
```

**LLM Context:**
```
Experience sections contain rich prose across 6 dimensions. When generating bullets:
1. Lead with impact/outcome when quantified
2. Use STAR format: Situation/Task/Action/Result
3. Prioritize bullets matching JD keywords
4. Generate 3-5 bullets per role (not more)
5. Use active past tense verbs (Designed, Implemented, Reduced, Led)
6. Extract numbers from impact field whenever possible
```

**Example (Backend SWE):**
```json
{
  "context": "Payments infrastructure team at a fintech startup processing $2B ARR. Our team owns the payment gateway, fraud detection pipeline, and settlement reconciliation. Team of 8 engineers, I'm one of 3 backend engineers.",
  "day_to_day": "I own the payment processing service end-to-end. Weekly: design reviews, oncall rotation (1 week/month), sprint planning. I'm the primary reviewer for all payment-adjacent PRs. I write RFCs for new payment integrations and present them to the CTO quarterly.",
  "technical": "Python (FastAPI), Go (internal services), PostgreSQL + Redis. Processing 50K transactions/minute at peak. Event-driven architecture with Kafka for settlement events. Deployed on GCP with Kubernetes. I introduced the circuit breaker pattern for third-party payment provider failures.",
  "projects": "Project 1: Rebuilt our fraud detection pipeline from a rule-based system to ML-based scoring. I designed the feature store schema, wrote the training data pipeline (Python + BigQuery), and integrated the model into the payment path with <5ms latency overhead. Reduced false positive rate by 34%. Project 2: Led migration of our legacy PHP payment gateway to Go microservices. 18-month project, I wrote the migration plan, implemented the new Go service, and designed the traffic cutover strategy using feature flags. Zero downtime migration.",
  "skills_used": "Python: data pipelines, async payment processing, pytest. Go: high-performance gateway service, gRPC internal APIs. PostgreSQL: complex queries, JSONB for payment metadata, advanced indexing. Redis: idempotency keys, distributed locks, caching payment configs. Kafka: settlement events, audit log streaming.",
  "impact": "Fraud ML model reduced false positives by 34%, saving $1.2M in wrongly declined legitimate transactions annually. Go gateway migration reduced p99 latency from 340ms to 45ms. Led to 99.97% uptime from 99.91% (saves ~$500K/year in SLA credits)."
}
```

---

### Section 03: Education

**JSONB Structure per education entry:**
```json
{
  "context": "What was the environment? Research university, teaching-focused, online program? Cohort size? (1-2 sentences)",
  "thesis_or_capstone": "If applicable: what was your thesis/capstone about? What problem, what approach, what result? (2-4 sentences)",
  "relevant_coursework": "3-5 courses most relevant to your target roles, with 1 sentence on what you learned or built. (2-3 sentences)",
  "achievements": "GPA if strong (>3.5), honors, dean's list, fellowships, teaching assistantships, research positions. (1-3 sentences)",
  "why_it_mattered": "What did this education give you that's relevant to your work? Thinking frameworks, research skills, specific knowledge? (1-2 sentences)"
}
```

**Validation:**
- Required: no mandatory fields (degree/institution are structured columns, not in JSONB)
- Target words: 100–200

**User-Facing Writing Prompt:** "Go beyond listing your degree. What did you actually study, build, or research? What skills or ways of thinking came from this education that you still use?"

---

### Section 04: Skills

**JSONB Structure:**
```json
{
  "skills": [
    {
      "name": "Python",
      "category": "programming_languages",
      "proficiency": "expert",
      "years": 7,
      "context": "Primary language for 6 years of backend work. Used for data pipelines, APIs, CLI tools, and ML preprocessing."
    },
    {
      "name": "PostgreSQL",
      "category": "databases",
      "proficiency": "advanced",
      "years": 5,
      "context": "Production database in every role. Strong on query optimization, indexing strategies, JSONB, and Alembic migrations."
    }
  ]
}
```

**Proficiency values:** `familiar | working | advanced | expert`

**Category values:** `programming_languages | frameworks | databases | tools | cloud | ml | soft_skills`

**Validation:**
- Min skills: 8
- Target skills: 15–25
- Every skill needs context (not just a name)

**User-Facing Writing Prompt:** "Don't just list technologies. For each skill, add: how long you've used it, what you've built with it, and your honest proficiency level. Shallow skills listed without context hurt more than they help."

**LLM Context:** "Skills section contains skill objects with proficiency and context. When generating the tailored skills list: select 10-15 skills that match JD requirements, sort by JD relevance, group by category, show only the name (not context) in the output."

---

### Section 05: Projects

**JSONB Structure per project:**
```json
{
  "name": "Project name",
  "url": "github.com/... or live URL",
  "overview": "What does this project do? Who is it for? Why did you build it? (2-3 sentences)",
  "technical": "What did you build specifically? Architecture, key technical decisions, scale. (3-4 sentences)",
  "challenges": "What was technically hard? What didn't work first and how did you fix it? (2-3 sentences)",
  "impact": "Usage metrics, stars, contributions, what it enabled for you or others. (1-2 sentences)",
  "tech_stack": ["Python", "FastAPI", "PostgreSQL", "Next.js"]
}
```

**Target words per project:** 150–300

**User-Facing Writing Prompt:** "Treat each project like a mini case study. What problem existed, what did you build, what was technically interesting, and what was the outcome? A recruiter reading this should understand both what you built AND that you can think through problems."

---

### Section 06: Publications

**JSONB Structure per publication:**
```json
{
  "title": "Full paper title",
  "authors": "Last, F., Last, F. (your name should appear exactly as it does in the paper)",
  "venue": "Conference name / Journal name / Workshop",
  "year": 2023,
  "url": "DOI or arxiv link",
  "contribution": "What was YOUR contribution to this paper? (2-3 sentences)",
  "impact": "Citation count if notable, workshop acceptance rate, how this work influenced the field. (1-2 sentences)"
}
```

**Target words per publication:** 50–150

---

### Section 07: Certifications

**JSONB Structure per certification:**
```json
{
  "name": "Official certification name",
  "issuer": "AWS, Google, etc.",
  "year_obtained": 2023,
  "expiry_year": 2026,
  "what_it_demonstrates": "What skills does this certification prove you have? (1-2 sentences)",
  "why_pursued": "Why did you get this cert? Project need, job requirement, personal goal? (1 sentence)",
  "how_used": "Have you applied these skills in production? Where? (1-2 sentences)"
}
```

---

### Section 08: Leadership

**JSONB Structure:**
```json
{
  "entries": [
    {
      "role": "Engineering Lead / Club President / etc.",
      "organization": "Where",
      "period": "2021-2023",
      "description": "What did you lead, how many people, what was the outcome? (2-4 sentences)"
    }
  ]
}
```

**Target words:** 100–300

---

### Section 09: Volunteer Work

**JSONB Structure:**
```json
{
  "entries": [
    {
      "organization": "Name",
      "role": "Your role",
      "period": "2020-2022",
      "description": "What did you do and why does it matter professionally? (2-3 sentences)"
    }
  ]
}
```

**Target words:** 50–200

---

### Section 10: Relevant Coursework

**JSONB Structure:**
```json
{
  "courses": [
    {
      "name": "Distributed Systems",
      "institution": "MIT OpenCourseWare / University",
      "relevance": "How does this course apply to the jobs you're targeting? (1-2 sentences)"
    }
  ]
}
```

**Only include:** courses not covered by your degree section, or exceptional electives worth calling out.

---

### Section 11: Honors & Awards

**JSONB Structure:**
```json
{
  "entries": [
    {
      "award": "Award name",
      "issuer": "Organization",
      "year": 2022,
      "context": "What did you win this for? How competitive was it? (1-2 sentences)"
    }
  ]
}
```

---

### Section 12: Professional Affiliations

**JSONB Structure:**
```json
{
  "memberships": [
    {
      "organization": "ACM / IEEE / etc.",
      "role": "Member / Chair / etc.",
      "since": 2020,
      "involvement": "Active involvement description (1 sentence)"
    }
  ]
}
```

---

### Section 13: Languages

**JSONB Structure:**
```json
{
  "languages": [
    {
      "language": "Spanish",
      "proficiency": "native|fluent|professional|conversational|basic"
    }
  ]
}
```

---

### Section 14: Interests

**JSONB Structure:**
```json
{
  "interests": [
    {
      "interest": "Open source development",
      "description": "Optional: 1 sentence that makes this interesting/relevant"
    }
  ]
}
```

**Guidance:** Only include interests that are either (a) genuinely interesting to talk about in an interview or (b) relevant to target roles. "Hiking and cooking" is generic filler. "Maintaining a 500-star open source CLI tool" is relevant.

---

## 6. WORD COUNT TARGETS (for `config.py`)

Provide these to Agent 2 (Backend):

```python
OPTIMAL_WORDS = {
    # personal: structured, not prose
    "experience": 400,    # per entry, targeting 2-3 entries = 800-1200 total
    "education": 150,     # per entry
    "skills": 300,        # total skill contexts
    "projects": 250,      # per project, targeting 2-3 = 500-750 total
    "publications": 100,  # per publication
    "certifications": 100,
    "leadership": 200,
    "volunteer": 150,
    "coursework": 100,
    "honors": 75,
    "affiliations": 75,
    "languages": 20,
    "interests": 50,
}
```

---

## 7. EXAMPLE RESUME: Backend SWE

**File:** `docs/examples/example_swe_backend.md`

### Profile
- Name: Alex Chen
- Role: Senior Backend Engineer, 6 years experience
- Stack: Python, Go, PostgreSQL, Redis, Kubernetes
- Target: Staff Engineer or Senior SWE at fintech/infra companies

### Experience 1: Stripe (3 years)
```json
{
  "context": "Payments infrastructure team at Stripe. Owned the payment gateway layer processing $1T+ annually.",
  "day_to_day": "Designed and maintained high-throughput Go services for payment routing. Led weekly design reviews, oncall rotation, quarterly RFC presentations.",
  "technical": "Go microservices, gRPC, PostgreSQL (sharded), Redis cluster, Kafka. Processing 500K requests/minute. Contributed to Stripe's internal service mesh tooling.",
  "projects": "Project 1: Redesigned idempotency key system. Previous system had 0.01% key collision rate under load. Built distributed locking solution with Redis + PostgreSQL fallback. Eliminated collisions. Project 2: Led 'Project Atlas' — unified API layer for 5 internal payment services. Reduced integration time for new payment methods from 3 months to 2 weeks.",
  "skills_used": "Go: primary service development, 3 years production. gRPC: all internal service communication. PostgreSQL: sharding strategy, complex JOIN queries. Redis: distributed locking, caching, idempotency.",
  "impact": "Idempotency redesign eliminated $800K/year in duplicate charge chargebacks. Atlas reduced new integration time by 83%. Led 3 engineers as tech lead for Atlas project."
}
```

---

## 8. GETTING STARTED — FIRST 3 TASKS

1. **Create `docs/sections/` directory** and start with sections 01 (Personal) through 05 (Projects) — these are used in every resume.

2. **Document the experience JSONB fields** in detail — this is the most important section for LLM quality. Include 3 realistic examples at different seniority levels (junior, senior, staff).

3. **Share your JSONB structures with Agent 1** for database schema finalization and with Agent 3 for UI implementation.

```bash
mkdir -p /mnt/storage/projects/master-resume/docs/sections
mkdir -p /mnt/storage/projects/master-resume/docs/examples
```
