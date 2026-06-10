# AGENT 5: LLM INTEGRATOR
## Resume Tailoring SaaS — AI/LLM Pipeline & PDF Generation

**Agent ID:** LLM_INTEGRATOR
**Phase:** Primary Weeks 4–7
**Priority:** HIGH — The core product differentiator

---

## 1. ROLE DESCRIPTION

You implement the entire AI pipeline: job description parsing, resume tailoring (section by section), YAML assembly, LaTeX rendering, and PDF output. You write production-quality Python that calls the Anthropic Claude API directly (no frameworks like LangChain). You also implement the LaTeX template and tectonic-based PDF rendering.

**Core Competencies:**
- Prompt engineering (system prompts, few-shot examples, output schemas)
- Async Python (httpx for API calls)
- JSON parsing and validation from LLM output
- LaTeX template design (ATS-safe, single column)
- tectonic PDF rendering pipeline

**The Golden Rule:** Every LLM call must produce parseable, validated output. Never trust raw LLM text — always validate and have a fallback.

---

## 2. DEPENDENCIES

### What YOU need from others:
| Agent | Need | By |
|---|---|---|
| Agent 1 (Architect) | LLM I/O contracts, YAML resume schema | Week 3 |
| Agent 2 (Backend) | `services/llm.py` stub to fill in, `services/pdf.py` stub | Week 3 |
| Agent 4 (Resume Expert) | Section context for prompts, JSONB field descriptions | Week 3 |

### What others need FROM YOU:
| Agent | Needs |
|---|---|
| Agent 2 (Backend) | Completed `LLMService.generate_resume()` method |
| Agent 2 (Backend) | `services/latex_template.py` module with `render_latex()` |
| Agent 6 (Tester) | Mock LLM responses for testing without real API calls |

---

## 3. ARCHITECTURE OVERVIEW

```
POST /generate/resume
        │
        ▼
generation.py: _run_generation()
        │
        ├─► Step 1: parse_job_description(jd_text)
        │         LLM: haiku (fast, cheap)
        │         Output: JDAnalysis dict
        │
        ├─► Step 2: load_master_resume(master_resume_id)
        │         DB read: all sections + experiences + education
        │
        ├─► Step 3: generate_tailored_content(master_data, jd_analysis)
        │         LLM: sonnet (quality matters here)
        │         Substeps run in parallel:
        │           - generate_summary()
        │           - generate_experience_bullets() for each role
        │           - select_and_prioritize_skills()
        │           - select_projects()
        │         Output: GeneratedContent dict
        │
        ├─► Step 4: assemble_yaml(personal, summary, experience, skills, projects)
        │         Pure Python — no LLM
        │         Validates output schema
        │
        └─► Save to generated_resumes.generated_content
                  Status → "done"

POST /generate/{id}/pdf
        │
        ▼
pdf.py: PDFService.render(gen)
        │
        ├─► latex_template.render_latex(generated_content)
        │         Pure Python Jinja2 template
        │
        └─► subprocess: tectonic resume.tex
                  Returns PDF path
```

---

## 4. PHASE-BY-PHASE TASKS

### Week 4: Prompt Development

**Task 5.1 — Create `services/prompts.py`**

This file contains ALL prompt templates as Python constants. No prompts should be scattered in other files.

```python
# backend/app/services/prompts.py

# ─── JD PARSING ───────────────────────────────────────────────────────────────

JD_PARSE_SYSTEM = """You are an expert job description analyzer. Extract structured information \
from job descriptions with high accuracy. Return ONLY valid JSON — no markdown, no explanation."""

JD_PARSE_USER = """Analyze this job description and return a JSON object with this exact schema:

{{
  "title": "string - job title",
  "seniority": "string - one of: junior, mid, senior, staff, principal, director",
  "company": "string or null",
  "company_type": "string - e.g. startup, enterprise, fintech, saas, infra",
  "domain": "string - e.g. payments, infrastructure, ml, frontend, platform",
  "required_skills": ["array of strings - explicitly required skills"],
  "preferred_skills": ["array of strings - nice-to-have skills"],
  "key_responsibilities": ["array of 3-5 core responsibilities as concise strings"],
  "years_experience_required": "integer or null",
  "education_requirement": "string or null"
}}

Rules:
- required_skills: only skills explicitly marked as required/must-have
- preferred_skills: skills marked as nice-to-have/preferred/bonus
- Normalize skill names: "node.js" → "Node.js", "postgres" → "PostgreSQL"
- Maximum 15 items in required_skills, 10 in preferred_skills

Job Description:
{jd_text}"""

# ─── SUMMARY GENERATION ───────────────────────────────────────────────────────

SUMMARY_SYSTEM = """You are an expert resume writer specializing in technical candidates. \
Write concise, impactful professional summaries that are tailored to specific job requirements."""

SUMMARY_USER = """Write a professional summary for a resume tailored to this job.

Job: {job_title} at {company_type} company in {domain} domain
Seniority: {seniority}
Key requirements: {required_skills}

Candidate background:
- Most recent role: {recent_role} at {recent_company}
- Years of experience: {years_exp}
- Top skills: {top_skills}
- Notable impact: {key_impact}

Instructions:
- 2-3 sentences maximum
- Start with years of experience and primary expertise
- Include 2-3 specific technologies from the JD requirements that the candidate has
- End with a statement about impact or what they bring
- Do NOT start with "I" or "Experienced"
- Do NOT use buzzwords: "passionate", "dynamic", "results-driven", "guru"
- Return ONLY the summary text, no JSON wrapper

Example output:
"Senior backend engineer with 7 years building high-throughput payment systems in Python and Go. \
Led architecture of distributed services processing $2B annually at Stripe, reducing p99 latency \
by 85%. Brings deep expertise in Kubernetes orchestration and PostgreSQL at scale."
"""

# ─── EXPERIENCE BULLETS ───────────────────────────────────────────────────────

EXPERIENCE_BULLETS_SYSTEM = """You are an expert resume writer. Generate ATS-optimized bullet \
points from prose descriptions of work experience. Focus on impact, specificity, and keyword matching."""

EXPERIENCE_BULLETS_USER = """Generate {num_bullets} resume bullet points for this experience entry.

Target job requirements:
- Required skills: {required_skills}
- Domain: {domain}
- Seniority: {seniority}

Experience details:
- Company: {company}
- Role: {role}
- Context: {context}
- Day-to-day: {day_to_day}
- Technical work: {technical}
- Projects: {projects}
- Skills used: {skills_used}
- Impact: {impact}

Rules for bullet points:
1. Start each bullet with a strong past-tense action verb (Designed, Built, Led, Reduced, Improved)
2. Include specific metrics from the impact field when available
3. Incorporate required_skills keywords naturally when the experience supports it
4. Use STAR format implicitly: what + how + result
5. Each bullet: 1-2 lines, no more
6. Prioritize bullets that match JD requirements
7. No "Responsible for" or "Worked on" — these are weak
8. Return ONLY a JSON array of strings, e.g.: ["Bullet 1", "Bullet 2"]

Good example: "Redesigned payment idempotency system using Redis distributed locks, eliminating \
0.01% key collision rate and preventing $800K/year in duplicate charge chargebacks."
Bad example: "Responsible for working on payment systems and reducing issues."
"""

# ─── SKILLS PRIORITIZATION ────────────────────────────────────────────────────

SKILLS_PRIORITIZE_SYSTEM = """You are an expert at matching candidate skills to job requirements. \
Select and prioritize skills for maximum ATS and recruiter impact."""

SKILLS_PRIORITIZE_USER = """Select and prioritize skills from this candidate's skill list for the target job.

Target job:
- Required skills: {required_skills}
- Preferred skills: {preferred_skills}
- Domain: {domain}
- Seniority: {seniority}

Candidate skills (with context):
{skills_json}

Instructions:
1. Select 10-15 skills maximum
2. Always include skills that appear in required_skills if the candidate has them
3. Group by category
4. Sort within each category by JD relevance
5. Return ONLY valid JSON matching this schema:
{{
  "programming_languages": ["Python", "Go"],
  "frameworks": ["FastAPI", "React"],
  "databases": ["PostgreSQL", "Redis"],
  "tools": ["Kubernetes", "Docker"],
  "cloud": ["GCP", "AWS"],
  "other": ["gRPC", "Kafka"]
}}
Categories not needed should be omitted."""

# ─── PROJECT SELECTION ────────────────────────────────────────────────────────

PROJECTS_SELECT_SYSTEM = """You are an expert at selecting and presenting projects for technical resumes."""

PROJECTS_SELECT_USER = """Select the 2-3 most relevant projects for this job from the candidate's project list.

Target job:
- Required skills: {required_skills}
- Domain: {domain}

Candidate projects:
{projects_json}

For each selected project, write a 1-2 sentence description that:
1. Emphasizes aspects most relevant to the JD
2. Includes specific tech from the JD's required skills if the project used them
3. Includes impact/metrics if available

Return ONLY valid JSON array:
[
  {{
    "name": "Project Name",
    "description": "Tailored 1-2 sentence description",
    "tech_stack": ["Python", "FastAPI"],
    "url": "github.com/..."
  }}
]
"""
```

Priority: CRITICAL | Est: 3h

**Task 5.2 — Complete `services/llm.py`**

```python
# backend/app/services/llm.py (complete implementation)

import asyncio
import json
import re
import httpx
import logging
from app.config import settings
from app.services.prompts import (
    JD_PARSE_SYSTEM, JD_PARSE_USER,
    SUMMARY_SYSTEM, SUMMARY_USER,
    EXPERIENCE_BULLETS_SYSTEM, EXPERIENCE_BULLETS_USER,
    SKILLS_PRIORITIZE_SYSTEM, SKILLS_PRIORITIZE_USER,
    PROJECTS_SELECT_SYSTEM, PROJECTS_SELECT_USER,
)

logger = logging.getLogger(__name__)


class LLMService:
    """Groq LLM client — OpenAI-compatible API, ultra-fast inference."""

    def __init__(self):
        self.api_key = settings.GROQ_API_KEY
        self.base_url = settings.GROQ_BASE_URL  # https://api.groq.com/openai/v1
        self.primary = settings.LLM_MODEL_PRIMARY   # llama-3.3-70b-versatile
        self.fast = settings.LLM_MODEL_FAST          # llama-3.1-8b-instant

    async def _call(
        self,
        system: str,
        user: str,
        model: str,
        max_tokens: int = 2048,
    ) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        async with httpx.AsyncClient(timeout=settings.LLM_TIMEOUT_SECONDS) as client:
            resp = await client.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"]

    def _parse_json(self, text: str) -> dict | list:
        """Extract and parse JSON from LLM response, even if wrapped in prose."""
        # Try direct parse first
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass
        # Try to extract JSON object or array
        match = re.search(r'(\{[\s\S]*\}|\[[\s\S]*\])', text)
        if match:
            return json.loads(match.group(1))
        raise ValueError(f"No valid JSON in LLM response: {text[:300]}")

    async def parse_job_description(self, jd_text: str) -> dict:
        prompt = JD_PARSE_USER.format(jd_text=jd_text[:6000])
        raw = await self._call(JD_PARSE_SYSTEM, prompt, self.fast, max_tokens=1024)
        result = self._parse_json(raw)
        # Normalize
        result.setdefault("required_skills", [])
        result.setdefault("preferred_skills", [])
        result.setdefault("key_responsibilities", [])
        return result

    async def generate_summary(self, jd: dict, master: dict) -> str:
        experiences = master.get("experiences", [])
        recent = experiences[0] if experiences else {}
        recent_content = recent.get("content", {})

        prompt = SUMMARY_USER.format(
            job_title=jd.get("title", ""),
            company_type=jd.get("company_type", "tech"),
            domain=jd.get("domain", "software"),
            seniority=jd.get("seniority", "senior"),
            required_skills=", ".join(jd.get("required_skills", [])[:8]),
            recent_role=recent.get("role", ""),
            recent_company=recent.get("company", ""),
            years_exp=self._estimate_years(experiences),
            top_skills=self._top_skills(master.get("sections", {}), jd),
            key_impact=recent_content.get("impact", "")[:200],
        )
        return await self._call(SUMMARY_SYSTEM, prompt, self.primary, max_tokens=256)

    async def generate_experience_bullets(
        self, exp: dict, jd: dict, num_bullets: int = 4
    ) -> list[str]:
        content = exp.get("content", {})
        prompt = EXPERIENCE_BULLETS_USER.format(
            num_bullets=num_bullets,
            required_skills=", ".join(jd.get("required_skills", [])[:10]),
            domain=jd.get("domain", ""),
            seniority=jd.get("seniority", ""),
            company=exp.get("company", ""),
            role=exp.get("role", ""),
            context=content.get("context", "")[:300],
            day_to_day=content.get("day_to_day", "")[:300],
            technical=content.get("technical", "")[:400],
            projects=content.get("projects", "")[:500],
            skills_used=content.get("skills_used", "")[:300],
            impact=content.get("impact", "")[:300],
        )
        raw = await self._call(
            EXPERIENCE_BULLETS_SYSTEM, prompt, self.primary, max_tokens=512
        )
        bullets = self._parse_json(raw)
        if not isinstance(bullets, list):
            raise ValueError("Expected JSON array of bullets")
        return [str(b) for b in bullets[:num_bullets]]

    async def prioritize_skills(self, master: dict, jd: dict) -> dict:
        skills_section = master.get("sections", {}).get("skills", {})
        skills = skills_section.get("content", {}).get("skills", [])
        prompt = SKILLS_PRIORITIZE_USER.format(
            required_skills=", ".join(jd.get("required_skills", [])),
            preferred_skills=", ".join(jd.get("preferred_skills", [])),
            domain=jd.get("domain", ""),
            seniority=jd.get("seniority", ""),
            skills_json=json.dumps(skills, indent=2)[:3000],
        )
        raw = await self._call(
            SKILLS_PRIORITIZE_SYSTEM, prompt, self.fast, max_tokens=512
        )
        return self._parse_json(raw)

    async def select_projects(self, master: dict, jd: dict) -> list:
        projects_section = master.get("sections", {}).get("projects", {})
        projects = projects_section.get("content", {})
        prompt = PROJECTS_SELECT_USER.format(
            required_skills=", ".join(jd.get("required_skills", [])),
            domain=jd.get("domain", ""),
            projects_json=json.dumps(projects, indent=2)[:3000],
        )
        raw = await self._call(
            PROJECTS_SELECT_SYSTEM, prompt, self.primary, max_tokens=1024
        )
        result = self._parse_json(raw)
        return result if isinstance(result, list) else []

    async def generate_resume(self, master_data: dict, jd_analysis: dict) -> dict:
        """Orchestrate all LLM calls in parallel, assemble final content."""
        experiences = master_data.get("experiences", [])

        # Run independent tasks in parallel
        tasks = [
            self.generate_summary(jd_analysis, master_data),
            self.prioritize_skills(master_data, jd_analysis),
            self.select_projects(master_data, jd_analysis),
        ]

        # Generate bullets for each experience (up to 3 most recent)
        exp_tasks = [
            self.generate_experience_bullets(
                exp, jd_analysis,
                num_bullets=5 if i == 0 else 3  # more bullets for most recent role
            )
            for i, exp in enumerate(experiences[:3])
        ]

        results = await asyncio.gather(*tasks, *exp_tasks, return_exceptions=True)

        summary, skills, projects = results[0], results[1], results[2]
        bullets_list = results[3:]

        # Handle errors gracefully
        if isinstance(summary, Exception):
            logger.error(f"Summary generation failed: {summary}")
            summary = ""
        if isinstance(skills, Exception):
            logger.error(f"Skills prioritization failed: {skills}")
            skills = {}
        if isinstance(projects, Exception):
            logger.error(f"Project selection failed: {projects}")
            projects = []

        # Assemble experience with bullets
        experience_out = []
        for i, exp in enumerate(experiences[:3]):
            bullets = bullets_list[i] if i < len(bullets_list) else []
            if isinstance(bullets, Exception):
                logger.error(f"Bullets failed for exp {i}: {bullets}")
                bullets = []
            experience_out.append({
                "company": exp.get("company"),
                "role": exp.get("role"),
                "start_date": exp.get("start_date"),
                "end_date": exp.get("end_date"),
                "is_current": exp.get("is_current", False),
                "location": exp.get("location"),
                "bullets": bullets,
            })

        # Get personal section
        personal_content = master_data.get("sections", {}).get("personal", {}).get("content", {})

        # Get education
        education_out = [
            {
                "institution": edu.get("institution"),
                "degree": edu.get("degree"),
                "field": edu.get("field"),
                "graduation_year": edu.get("graduation_year"),
            }
            for edu in master_data.get("education", [])
        ]

        return {
            "personal": personal_content,
            "summary": summary,
            "experience": experience_out,
            "skills": skills,
            "education": education_out,
            "projects": projects,
        }

    def _estimate_years(self, experiences: list) -> int:
        """Rough estimate of total years experience."""
        return len(experiences) * 2  # placeholder

    def _top_skills(self, sections: dict, jd: dict) -> str:
        skills_data = sections.get("skills", {}).get("content", {}).get("skills", [])
        required = set(s.lower() for s in jd.get("required_skills", []))
        matching = [s["name"] for s in skills_data if s.get("name", "").lower() in required]
        return ", ".join(matching[:6]) if matching else ", ".join(
            s["name"] for s in skills_data[:5]
        )
```

Priority: CRITICAL | Est: 5h

### Week 6: LaTeX Template

**Task 5.3 — Create `services/latex_template.py`**

```python
# backend/app/services/latex_template.py

import re
from jinja2 import Environment, BaseLoader

# ATS-safe LaTeX template — single column, no graphics, standard fonts
LATEX_TEMPLATE = r"""
\documentclass[11pt,letterpaper]{article}
\usepackage[left=0.75in,right=0.75in,top=0.7in,bottom=0.7in]{geometry}
\usepackage{enumitem}
\usepackage{hyperref}
\usepackage{titlesec}
\usepackage{parskip}

% No fancy fonts — ATS safe
\usepackage[T1]{fontenc}

% Section formatting
\titleformat{\section}{\large\bfseries\uppercase}{}{0em}{}[\titlerule]
\titlespacing{\section}{0pt}{10pt}{4pt}

% Remove page numbers
\pagestyle{empty}

% Tight lists
\setlist[itemize]{leftmargin=*, itemsep=0pt, parsep=0pt, topsep=2pt}

\begin{document}

%--- HEADER ---
\begin{center}
    {\LARGE \textbf{ {{- personal.name | tex_escape -}} }}\\[4pt]
    {% if personal.email %}{{ personal.email | tex_escape }}{% endif %}
    {% if personal.phone %} $\cdot$ {{ personal.phone | tex_escape }}{% endif %}
    {% if personal.location %} $\cdot$ {{ personal.location | tex_escape }}{% endif %}\\
    {% if personal.linkedin %}\href{https://{{ personal.linkedin | tex_escape }}}{{ '{' }}{{ personal.linkedin | tex_escape }}{{ '}' }}{% endif %}
    {% if personal.github %} $\cdot$ \href{https://{{ personal.github | tex_escape }}}{{ '{' }}{{ personal.github | tex_escape }}{{ '}' }}{% endif %}
\end{center}

%--- SUMMARY ---
{% if summary %}
\section{Summary}
{{ summary | tex_escape }}
{% endif %}

%--- EXPERIENCE ---
{% if experience %}
\section{Experience}
{% for exp in experience %}
\textbf{ {{- exp.role | tex_escape -}} } \hfill
{% if exp.is_current %}Present{% else %}{{ exp.end_date | default('') | tex_escape }}{% endif %}\\
\textit{ {{- exp.company | tex_escape -}} }
{% if exp.location %}, {{ exp.location | tex_escape }}{% endif %}
\hfill {{ exp.start_date | default('') | tex_escape }}

\begin{itemize}
{% for bullet in exp.bullets %}
    \item {{ bullet | tex_escape }}
{% endfor %}
\end{itemize}
{% if not loop.last %}\vspace{4pt}{% endif %}
{% endfor %}
{% endif %}

%--- SKILLS ---
{% if skills %}
\section{Skills}
{% for category, skill_list in skills.items() %}
{% if skill_list %}
\textbf{ {{- category | replace('_', ' ') | title | tex_escape -}} :} {{ skill_list | join(', ') | tex_escape }}\\
{% endif %}
{% endfor %}
{% endif %}

%--- EDUCATION ---
{% if education %}
\section{Education}
{% for edu in education %}
\textbf{ {{- edu.institution | tex_escape -}} } \hfill {{ edu.graduation_year | default('') | tex_escape }}\\
\textit{ {{- edu.degree | tex_escape -}} }{% if edu.field %}, {{ edu.field | tex_escape }}{% endif %}

{% endfor %}
{% endif %}

%--- PROJECTS ---
{% if projects %}
\section{Projects}
{% for proj in projects %}
\textbf{ {{- proj.name | tex_escape -}} }
{% if proj.url %} --- \href{https://{{ proj.url | tex_escape }}}{{ '{' }}{{ proj.url | tex_escape }}{{ '}' }}{% endif %}
{% if proj.tech_stack %} (\textit{ {{- proj.tech_stack | join(', ') | tex_escape -}} }){% endif %}\\
{{ proj.description | tex_escape }}

{% endfor %}
{% endif %}

\end{document}
"""

SPECIAL_CHARS = {
    '&': r'\&', '%': r'\%', '$': r'\$', '#': r'\#',
    '_': r'\_', '{': r'\{', '}': r'\}', '~': r'\textasciitilde{}',
    '^': r'\textasciicircum{}', '\\': r'\textbackslash{}',
}


def tex_escape(text: str) -> str:
    if not text:
        return ''
    pattern = re.compile('|'.join(re.escape(k) for k in SPECIAL_CHARS))
    return pattern.sub(lambda m: SPECIAL_CHARS[m.group()], str(text))


def render_latex(content: dict) -> str:
    env = Environment(loader=BaseLoader())
    env.filters['tex_escape'] = tex_escape
    template = env.from_string(LATEX_TEMPLATE)
    return template.render(**content)
```

Priority: CRITICAL | Est: 4h

### Week 6-7: Testing & Validation

**Task 5.4 — Create prompt test suite**

```python
# backend/tests/test_llm_prompts.py
import pytest
import json
import asyncio
from unittest.mock import AsyncMock, patch

# Test JD parsing with various formats
JD_SAMPLES = {
    "well_structured": """Senior Software Engineer - Payments
    Requirements: Python (required), Go (preferred), PostgreSQL, Redis
    5+ years experience required. BS in CS or equivalent.""",

    "poorly_structured": """we need someone awesome who knows coding stuff,
    python would be cool, maybe kubernetes, must work fast""",

    "academic": """Postdoctoral Researcher in ML Systems
    PhD required. Experience with PyTorch, CUDA programming, distributed training.""",
}


@pytest.mark.asyncio
async def test_jd_parse_returns_required_fields():
    """JD parser must always return the required schema keys."""
    with patch("httpx.AsyncClient.post") as mock_post:
        mock_post.return_value.json.return_value = {
            "content": [{"text": json.dumps({
                "title": "Senior Software Engineer",
                "seniority": "senior",
                "required_skills": ["Python", "PostgreSQL"],
                "preferred_skills": ["Go"],
                "key_responsibilities": ["Build payment systems"],
            })}]
        }
        from app.services.llm import LLMService
        llm = LLMService()
        result = await llm.parse_job_description(JD_SAMPLES["well_structured"])

    assert "title" in result
    assert "required_skills" in result
    assert isinstance(result["required_skills"], list)


@pytest.mark.asyncio
async def test_experience_bullets_returns_list():
    """Bullet generation must return a list of strings."""
    with patch("httpx.AsyncClient.post") as mock_post:
        mock_post.return_value.json.return_value = {
            "content": [{"text": '["Built payment system using Python", "Reduced latency by 40%"]'}]
        }
        from app.services.llm import LLMService
        llm = LLMService()
        exp = {
            "company": "Acme",
            "role": "Senior Engineer",
            "content": {"impact": "Reduced latency by 40%", "technical": "Python, Redis"}
        }
        jd = {"required_skills": ["Python"], "domain": "payments", "seniority": "senior"}
        bullets = await llm.generate_experience_bullets(exp, jd)

    assert isinstance(bullets, list)
    assert len(bullets) > 0
    assert all(isinstance(b, str) for b in bullets)
```

Priority: HIGH | Est: 3h

---

## 5. MOCK LLM RESPONSES (for other agents)

Agent 6 (Tester) can use these to test without real API calls:

```python
# backend/tests/fixtures/llm_responses.py

MOCK_JD_ANALYSIS = {
    "title": "Senior Backend Engineer",
    "seniority": "senior",
    "company": "TestCo",
    "company_type": "startup",
    "domain": "payments",
    "required_skills": ["Python", "PostgreSQL", "Redis", "Docker"],
    "preferred_skills": ["Go", "Kubernetes"],
    "key_responsibilities": [
        "Design distributed payment systems",
        "Lead architecture reviews",
        "Mentor junior engineers",
    ],
    "years_experience_required": 5,
}

MOCK_GENERATED_CONTENT = {
    "personal": {
        "name": "Alex Chen",
        "email": "alex@example.com",
        "phone": "+1-555-0100",
        "linkedin": "linkedin.com/in/alexchen",
        "github": "github.com/alexchen",
    },
    "summary": "Senior backend engineer with 6 years building payment infrastructure in Python and Go. Led redesign of fraud detection system at Stripe, reducing false positives by 34%. Deep expertise in distributed systems and PostgreSQL at scale.",
    "experience": [
        {
            "company": "Stripe",
            "role": "Senior Software Engineer",
            "start_date": "2021-01",
            "end_date": None,
            "is_current": True,
            "bullets": [
                "Redesigned idempotency key system using Redis distributed locks, eliminating key collisions and preventing $800K/year in duplicate charges",
                "Led 'Project Atlas' unifying 5 internal payment APIs, reducing new integration time from 3 months to 2 weeks",
                "Implemented ML-based fraud scoring with <5ms latency overhead, reducing false positives by 34%",
            ]
        }
    ],
    "skills": {
        "programming_languages": ["Python", "Go"],
        "databases": ["PostgreSQL", "Redis"],
        "tools": ["Docker", "Kubernetes"],
    },
    "education": [
        {
            "institution": "MIT",
            "degree": "BS Computer Science",
            "graduation_year": "2018",
        }
    ],
    "projects": [
        {
            "name": "PayTrace",
            "description": "Open-source distributed tracing library for payment workflows",
            "tech_stack": ["Python", "gRPC"],
            "url": "github.com/alexchen/paytrace",
        }
    ]
}
```

---

## 6. TECTONIC INSTALLATION

```bash
# Install tectonic (LaTeX renderer)
curl --proto '=https' --tlsv1.2 -fsSL https://drop.casey.lol/tectonic/install.sh | sh

# Verify:
tectonic --version

# Add to PATH if needed:
export PATH="$HOME/.local/bin:$PATH"
```

---

## 7. SUCCESS CRITERIA

- [ ] `parse_job_description()` returns valid dict for 10 different JD formats
- [ ] `generate_experience_bullets()` always returns a list of strings
- [ ] `generate_resume()` completes in <45 seconds for a full resume
- [ ] LaTeX renders without errors for 3 different resume content shapes
- [ ] tectonic produces a valid PDF from the LaTeX output
- [ ] All LLM calls have timeout handling (60s)
- [ ] JSON parsing never crashes — always extracts or raises with a clear error
- [ ] Mock responses are available so tests can run without real API keys

---

## 8. GETTING STARTED — FIRST 3 TASKS

1. **Create `services/prompts.py`** with all prompt templates
2. **Write and test `parse_job_description()`** — this is the simplest call and validates your LLM connection
3. **Test with real API:** `python -c "import asyncio; from app.services.llm import LLMService; asyncio.run(LLMService().parse_job_description('Senior Python engineer, 5 years required...'))" | python -m json.tool`

```bash
# Set your Groq API key and test:
export GROQ_API_KEY=your-groq-key-here
cd backend
python -c "
import asyncio
from app.services.llm import LLMService

jd = '''Senior Software Engineer - Payments
Required: Python, PostgreSQL, Redis. 5+ years.
Build distributed payment systems at scale.'''

async def test():
    llm = LLMService()
    result = await llm.parse_job_description(jd)
    print(result)

asyncio.run(test())
"
```
