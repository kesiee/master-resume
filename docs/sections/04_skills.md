# Section: Skills

## Purpose
Provides a structured, contextualized inventory of all technical and professional skills so the LLM can select and prioritize the most relevant ones for each target job.

## JSONB Structure
```json
{
  "skills": [
    {
      "name": "Python",
      "category": "programming_languages",
      "proficiency": "expert",
      "years": 7,
      "context": "Primary language for 6 years of backend work. Used for data pipelines, async APIs, ML preprocessing, and CLI tooling. Comfortable with async/await, type hints, pytest, and packaging."
    },
    {
      "name": "PostgreSQL",
      "category": "databases",
      "proficiency": "advanced",
      "years": 5,
      "context": "Production database in every professional role. Strong on query optimization, JSONB, advanced indexing, CTEs, window functions, and Alembic migrations."
    }
  ]
}
```

### Proficiency Values
- `familiar` — have used it on a project, can read the code, not production-ready
- `working` — comfortable building features, need to look things up sometimes
- `advanced` — confident in production, know the internals, can mentor others
- `expert` — deep expertise, could write a book chapter, go-to person on the team

### Category Values
- `programming_languages`
- `frameworks`
- `databases`
- `tools`
- `cloud`
- `ml`
- `soft_skills`

## Validation Rules
- Min skills: 8
- Target skills: 15–25
- Every skill needs a non-empty context field
- Each skill context: minimum 1 sentence, target 2-3 sentences

## User-Facing Writing Prompt
Don't just list technology names. For each skill, answer: How long have you used it? What have you built with it? What's your honest proficiency level?

Shallow skills listed without context hurt more than they help — a recruiter asking "tell me about your Redis experience" expects substance, not "I've used it."

## LLM Context
Skills section contains an array of skill objects with proficiency and context. When generating the tailored skills output:
1. Select 10-15 skills maximum for the output resume
2. Always include skills that appear in JD required_skills if the candidate has them
3. Group by category in output
4. Sort within each category by JD relevance (required > preferred > other)
5. Show only skill names in the output (not context — that was used internally)
6. Match normalized names to JD spelling where sensible (e.g., "Node" → "Node.js")

## Example Content
```json
{
  "skills": [
    {
      "name": "Python",
      "category": "programming_languages",
      "proficiency": "expert",
      "years": 7,
      "context": "Primary language across all professional roles. Built payment processing services, data pipelines, ML training scripts, and REST APIs. Deep knowledge of async patterns, type annotations, pytest, and packaging."
    },
    {
      "name": "Go",
      "category": "programming_languages",
      "proficiency": "advanced",
      "years": 3,
      "context": "Used at Stripe for high-performance gateway services. Comfortable with goroutines, channels, gRPC, and the standard library. Wrote 40K lines of production Go."
    },
    {
      "name": "PostgreSQL",
      "category": "databases",
      "proficiency": "advanced",
      "years": 5,
      "context": "Primary relational database in every role. Strong on indexing strategy, EXPLAIN ANALYZE, JSONB, CTEs, window functions, and schema migrations with Alembic."
    },
    {
      "name": "Redis",
      "category": "databases",
      "proficiency": "working",
      "years": 3,
      "context": "Used for distributed locking, idempotency keys, and response caching. Implemented Redis Sentinel setup for HA at Acme."
    },
    {
      "name": "Kubernetes",
      "category": "tools",
      "proficiency": "working",
      "years": 2,
      "context": "Deploy and manage services on GKE. Comfortable with Deployments, Services, ConfigMaps, and HPA. Not a cluster admin but can debug Pod issues."
    }
  ]
}
```

## Common Mistakes
- Listing technologies with no context sentence
- Rating yourself expert in things you only used once in a tutorial
- Including every technology you've ever touched — 30+ skills dilutes the signal
- Not listing proficiency level — recruiter assumes the worst
- Listing soft skills like "teamwork" without specifics
