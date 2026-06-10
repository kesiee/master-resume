# Section: Work Experience

## Purpose
The most important section. Each entry provides rich prose across 6 dimensions so the LLM can generate specific, metrics-driven bullets tailored to the target job's requirements.

## JSONB Structure (per experience entry — stored in `experiences` table)
```json
{
  "context": "What does the company/team actually do? What product are you part of? What is your team's mission? (2-4 sentences)",
  "day_to_day": "What are your typical weekly responsibilities? What meetings, reviews, decisions, collaborations? What do you own end-to-end? (3-5 sentences)",
  "technical": "What is the technical depth? Languages, systems, architecture, scale (users, requests/sec, data size, team size). (3-5 sentences)",
  "projects": "Describe 2-3 notable projects in detail: what problem existed, what you built, how it worked technically, challenges you overcame, what changed as a result. (5-10 sentences)",
  "skills_used": "List each technology with context — not just 'used Python' but 'used Python for async data pipelines processing 100M events/day.' (2-4 sentences)",
  "impact": "Quantified outcomes: latency reduced by X%, revenue impact $Y, saved N hours/week, team grew from A to B. Be specific with numbers. (2-4 sentences)"
}
```

## Validation Rules
- Required fields: context, technical, impact
- Recommended: day_to_day, projects, skills_used
- Min total words per entry: 150
- Target total words per entry: 300–500
- Max total words per entry: 800

## User-Facing Writing Prompt
Write about this role as if briefing a senior interviewer who needs to deeply understand your work.

**Context:** What does your team/company actually build? Not just the industry — what specifically does your product do, and what is your team responsible for?

**Day-to-Day:** What does a typical week look like? What decisions do you own? Who do you collaborate with and how?

**Technical:** What systems do you work with? What's the scale? What architecture patterns? What languages/tools and at what depth?

**Projects:** Pick 2-3 projects you're proud of. For each: what was the problem, what did you design and build, what was technically hard, and what was the outcome?

**Skills:** Which tools and languages did you use in this role, and HOW — not just a list, but in what context?

**Impact:** What changed because of your work? Include numbers whenever possible: latency, revenue, reliability, cost savings, time saved.

## LLM Context
Experience sections contain rich prose across 6 dimensions. When generating tailored bullets:
1. Lead with impact/outcome when a number is available
2. Use implicit STAR format: action + how + result
3. Prioritize bullets that incorporate JD required_skills keywords naturally
4. Generate 3-5 bullets per role (5 for most recent, 3 for older roles)
5. Use strong past-tense action verbs: Designed, Implemented, Led, Reduced, Built, Eliminated, Improved
6. Never use "Responsible for" or "Worked on" — these are passive and weak
7. Extract specific numbers from the impact field whenever they exist
8. Keep each bullet to 1-2 lines maximum

## Example Content
```json
{
  "context": "Payments infrastructure team at a fintech startup processing $2B ARR. Our team owns the payment gateway, fraud detection pipeline, and settlement reconciliation. Team of 8 engineers; I'm one of 3 backend engineers. Direct report to the VP Engineering.",
  "day_to_day": "I own the payment processing service end-to-end. Weekly: design reviews, oncall rotation (1 week/month), sprint planning. I'm the primary reviewer for all payment-adjacent PRs. I write RFCs for new payment integrations and present them to the CTO quarterly.",
  "technical": "Python (FastAPI), Go (internal services), PostgreSQL + Redis. Processing 50K transactions/minute at peak. Event-driven architecture with Kafka for settlement events. Deployed on GCP with Kubernetes. I introduced the circuit breaker pattern for third-party payment provider failures.",
  "projects": "Project 1: Rebuilt fraud detection pipeline from rule-based to ML-based scoring. I designed the feature store schema, wrote the training data pipeline in Python + BigQuery, and integrated the model into the payment path with less than 5ms latency overhead. Reduced false positive rate by 34%. Project 2: Led migration of legacy PHP payment gateway to Go microservices. 18-month project; I wrote the migration plan, implemented the Go service, and designed the traffic cutover strategy using feature flags. Zero-downtime migration.",
  "skills_used": "Python: async payment processing, data pipelines, pytest. Go: high-performance gateway service, gRPC internal APIs. PostgreSQL: complex queries, JSONB for payment metadata, advanced indexing strategies. Redis: idempotency keys, distributed locks, config caching. Kafka: settlement event streaming, audit log.",
  "impact": "Fraud ML model reduced false positives by 34%, saving $1.2M annually in wrongly-declined legitimate transactions. Go gateway migration reduced p99 latency from 340ms to 45ms. Contributed to overall uptime improvement from 99.91% to 99.97% (saves approximately $500K/year in SLA credits)."
}
```

## Common Mistakes
- Writing only what the company does, not what YOU did
- Listing technologies without context for how or why they were used
- Omitting impact: "Built X" without "which resulted in Y"
- Only describing day-to-day work without any projects or achievements
- Using company jargon that means nothing outside the company
- Word counts below 150 — not enough signal for the LLM to generate good bullets
