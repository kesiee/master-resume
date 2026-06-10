# Section: Projects

## Purpose
Demonstrates what you build outside of work — personal projects, open source contributions, and side ventures — showing initiative, depth, and the ability to ship end-to-end.

## JSONB Structure
```json
{
  "projects": [
    {
      "name": "Project name",
      "url": "github.com/username/repo or live URL",
      "overview": "What does this project do? Who is it for? Why did you build it? (2-3 sentences)",
      "technical": "What did you build specifically? Architecture decisions, scale, key technical choices. (3-4 sentences)",
      "challenges": "What was technically hard? What didn't work first and how did you fix it? (2-3 sentences)",
      "impact": "Usage metrics, GitHub stars, contributions, what it enabled for you or others. (1-2 sentences)",
      "tech_stack": ["Python", "FastAPI", "PostgreSQL", "Next.js"]
    }
  ]
}
```

## Validation Rules
- Min projects: 1 (if section is filled)
- Target projects: 2–4
- Target words per project: 150–300
- Required per project: name, overview, technical
- Strongly recommended: url (if it exists publicly)

## User-Facing Writing Prompt
Treat each project like a mini case study. A recruiter reading this should understand:
1. What problem existed before your project
2. What you built and the key technical decisions you made
3. What was technically interesting or hard
4. What happened as a result

Don't just describe what the project does — describe what YOU thought through, decided, and built.

## LLM Context
Projects section contains an array of project objects. When selecting and generating tailored project descriptions:
1. Select 2-3 projects that best match JD required_skills and domain
2. Write a 1-2 sentence description emphasizing the aspects most relevant to the JD
3. Include tech from JD's required_skills list if the project used them
4. Include impact/metrics if available
5. Format: project name, tech stack (inline), tailored description

## Example Content
```json
{
  "projects": [
    {
      "name": "Resume Tailor",
      "url": "github.com/alexchen/resume-tailor",
      "overview": "AI-powered SaaS that generates tailored resume versions from a master resume and a job description. Built to solve my own frustration with manually editing resumes for each application.",
      "technical": "FastAPI backend with async LLM calls to Groq API for JD parsing and content generation. PostgreSQL + SQLModel for the data layer. Next.js 14 frontend with Supabase OAuth. LaTeX PDF generation via tectonic. Deployed on Fly.io with Redis for rate limiting.",
      "challenges": "Getting consistent JSON output from the LLM required careful prompt engineering with explicit schemas and fallback regex extraction. The LaTeX template needed to handle missing sections gracefully without breaking compilation.",
      "impact": "Used by 50+ beta users. Generated 200+ tailored resumes in the first month. Open sourced with 120 GitHub stars.",
      "tech_stack": ["Python", "FastAPI", "PostgreSQL", "Redis", "Next.js", "TypeScript", "Groq API"]
    },
    {
      "name": "PayTrace",
      "url": "github.com/alexchen/paytrace",
      "overview": "Open-source distributed tracing library for payment workflow debugging. Built after spending weeks diagnosing a subtle double-charge bug with no observability tooling.",
      "technical": "Python library that wraps httpx and sqlalchemy to emit structured trace events. Supports OpenTelemetry export format. Uses context variables to propagate trace IDs across async boundaries without passing them manually.",
      "challenges": "Making the library zero-config for simple cases while still supporting advanced configuration required careful API design. Async context propagation across thread pool executors was unexpectedly tricky.",
      "impact": "400+ GitHub stars. Used by 3 production fintech startups. Featured in the Python Bytes podcast (episode 312).",
      "tech_stack": ["Python", "OpenTelemetry", "gRPC", "asyncio"]
    }
  ]
}
```

## Common Mistakes
- Only describing what the project does, not what you built or why it was hard
- No URL when the project is public — always link to the repo
- Listing tutorial projects (Todo app, weather app) without substantial technical depth
- Tech stack listed but no explanation of how it was used in the architecture
- Generic description that could apply to any similar project
