"""
All LLM prompt templates live here.
No prompts should be scattered in other files — centralize here for easy tuning.
"""

# ── JD Parsing ────────────────────────────────────────────────

JD_PARSE_SYSTEM = (
    "You are an expert job description analyzer. Extract structured information "
    "from job descriptions with high accuracy. Return ONLY valid JSON — no markdown, "
    "no explanation, no code fences."
)

JD_PARSE_USER = """Analyze this job description and return a JSON object with this exact schema:

{{
  "title": "string - job title",
  "seniority": "string - one of: junior, mid, senior, staff, principal, director",
  "company": "string or null",
  "company_type": "string - e.g. startup, enterprise, fintech, saas, infra",
  "domain": "string - e.g. payments, infrastructure, ml, frontend, platform",
  "required_skills": ["array of skill name strings"],
  "preferred_skills": ["array of skill name strings"],
  "key_responsibilities": ["array of 3-5 core responsibilities as concise strings"],
  "years_experience_required": "integer or null",
  "education_requirement": "string or null"
}}

SKILL EXTRACTION RULES — apply every rule carefully:

1. OR patterns: when multiple skills appear with "or" (e.g., "Python or Java", "AWS or GCP or Azure"), include EVERY option as a separate item in the appropriate list.

2. ONE-OR-MORE patterns: when the JD says "one or more of (X, Y, Z)" or lists tools/frameworks in a group, include ALL items from that group.

3. Classification — put in required_skills if the JD says:
   - "experience with X" (as a main bullet point requirement)
   - "hands-on experience with X"
   - "3+ years of X"
   - programming languages mentioned as core requirements

4. Classification — put in preferred_skills if the JD says:
   - "X is a plus" / "X is preferred" / "nice to have" / "bonus"
   - "familiarity with" / "exposure to"
   - "experience with Databricks is a plus" → Databricks = preferred

5. Do NOT duplicate: if a skill is in required_skills, do NOT repeat it in preferred_skills.

6. Normalize names: "node.js"→"Node.js", "postgres"→"PostgreSQL", "pytorch"→"PyTorch", "tensorflow"→"TensorFlow", "scikit-learn"→"Scikit-learn", "lightgbm"→"LightGBM", "mlflow"→"MLflow", "sagemaker"→"Amazon SageMaker", "huggingface"→"Hugging Face Transformers"

7. Maximum 25 items in required_skills, 20 in preferred_skills.

8. If a field is not mentioned, use null (not an empty string).

Job Description:
{jd_text}"""


# ── Summary Generation ────────────────────────────────────────

SUMMARY_SYSTEM = (
    "You are a professional resume writer. "
    "You write concrete, specific, ATS-optimized summaries. "
    "You never use vague filler phrases or output template placeholders."
)

SUMMARY_USER = """Write a 2-4 sentence professional summary for a resume.

TARGET JOB
- Title: {job_title}
- Seniority: {seniority}
- Company type: {company_type}
- Domain: {domain}
- Key JD keywords (for ATS): {required_skills}

CANDIDATE DATA
- Years of experience: {years_exp}
- Most recent role: {recent_role} at {recent_company}
- Verified skills (ONLY these may appear in the summary): {top_skills}
- Measurable achievements / impact: {key_impact}

STRUCTURE — write in this order:
1. Professional identity: "[X] years of experience in [area]" or "[Role] with [X] years in [domain]"
2. Key skills: 2-3 specific technologies/tools — pulled ONLY from "Verified skills" above
3. Achievement: ONE specific, quantified result from the "achievements" field if data is available
4. Value add: how they bring value to this specific role/domain

STRICT RULES:
- If "Verified skills" is empty, skip rule 2 entirely — do NOT mention any technology
- If no quantified achievements are available, skip rule 3 — do NOT invent metrics
- NEVER output placeholder text like "undefined areas", "not specified", "various technologies", "a notable impact", "unique perspective"
- Do NOT start with: I, My, Dynamic, Passionate, Results-driven, Experienced, Seasoned, Skilled
- Do NOT use: hard-working, team player, responsible for, worked on, involved in, guru, ninja, rockstar
- Return ONLY the summary paragraph — no quotes, no JSON, no labels, no markdown

GOOD EXAMPLE:
Data engineer with 5 years building end-to-end ML pipelines and ETL systems in Python and Apache Spark. Reduced data processing latency by 40% at Acme Corp by re-architecting batch workflows into streaming pipelines on GCP. Deep experience in PostgreSQL optimization and real-time feature engineering for production ML systems.

BAD EXAMPLE (never do this):
3 years of experience in machine learning, with expertise in undefined areas. Utilizing skills in not specified technologies to drive impact. Bringing a unique perspective with potential to make a notable impact.
"""


# ── Experience Bullets ────────────────────────────────────────

EXPERIENCE_BULLETS_SYSTEM = (
    "You are an expert resume writer. Generate ATS-optimized bullet points "
    "from prose descriptions of work experience. Focus on impact, specificity, "
    "and keyword matching to the job description."
)

EXPERIENCE_BULLETS_USER = """Generate up to {num_bullets} resume bullet points for this experience entry.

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

CRITICAL RULE — NO HALLUCINATION:
If the experience details above are empty, vague, or contain fewer than 15 meaningful words in total across all fields, return an EMPTY array []. Do NOT invent, assume, or fabricate details that are not explicitly stated in the experience fields. Only generate bullets from information that is explicitly provided.

Rules for bullet points:
1. Start each bullet with a strong past-tense action verb (Designed, Built, Led, Reduced, Improved, Implemented, Architected, Eliminated)
2. Include specific metrics from the impact field when available — do NOT invent metrics
3. Incorporate required_skills keywords naturally only when the experience actually supports it
4. Use implicit STAR format: action + how + result
5. Each bullet: 1-2 lines maximum
6. Prioritize bullets that match JD required_skills
7. Never use "Responsible for" or "Worked on" — these are weak passive phrases
8. Return ONLY a JSON array of strings, no other text

Good example: ["Redesigned payment idempotency system using Redis distributed locks, eliminating 0.01% key collision rate and preventing $800K/year in duplicate charge chargebacks.", "Led migration of PHP payment gateway to Go microservices with zero-downtime cutover, reducing p99 latency from 340ms to 45ms."]
Bad example: ["Responsible for working on payment systems.", "Was involved in reducing latency."]

Return format: ["bullet 1", "bullet 2", ...] or [] if experience details are empty/insufficient"""


# ── Skills Prioritization ─────────────────────────────────────

SKILLS_PRIORITIZE_SYSTEM = (
    "You are an expert at matching candidate skills to job requirements. "
    "Select and prioritize skills for maximum ATS and recruiter impact."
)

SKILLS_PRIORITIZE_USER = """Select and prioritize skills from this candidate's skill list for the target job.

Target job:
- Required skills: {required_skills}
- Preferred skills: {preferred_skills}
- Domain: {domain}
- Seniority: {seniority}

Candidate skills (ONLY use skills from this list — do NOT add any others):
{skills_json}

CRITICAL — NO FABRICATION:
You MUST only include skills that are explicitly listed in the candidate's skills above.
Do NOT add any skill, tool, language, or technology from the job requirements that is not in the candidate's list.
If the candidate does not have a required skill, simply omit it — never invent it.

Instructions:
1. Select 10-15 skills maximum, choosing ONLY from the candidate's list above
2. Prioritize skills that overlap with the JD's required_skills and preferred_skills
3. Group by category
4. Sort within each category by JD relevance (required first, preferred second, other third)
5. Return ONLY valid JSON — no other text, no markdown

Return format:
{{
  "programming_languages": ["Python", "Go"],
  "frameworks": ["FastAPI", "React"],
  "databases": ["PostgreSQL", "Redis"],
  "tools": ["Kubernetes", "Docker"],
  "cloud": ["GCP", "AWS"],
  "other": ["gRPC", "Kafka"]
}}

Omit categories that have no matching skills."""


# ── Project Selection ─────────────────────────────────────────

PROJECTS_SELECT_SYSTEM = (
    "You are an expert at selecting and presenting projects for technical resumes. "
    "Choose projects that best match the target job requirements and write compelling descriptions."
)

PROJECTS_SELECT_USER = """Select the 2-3 most relevant projects for this job from the candidate's project list.

Target job:
- Required skills: {required_skills}
- Domain: {domain}

Candidate projects (full detail):
{projects_json}

For each selected project, write a 1-2 sentence description that:
1. Emphasizes aspects most relevant to the JD domain and required_skills
2. Includes specific technologies from the JD's required_skills if the project used them
3. Includes impact metrics if available in the project data
4. Is concise and specific — not generic

Return ONLY a valid JSON array — no other text, no markdown:
[
  {{
    "name": "Project Name",
    "description": "Tailored 1-2 sentence description",
    "tech_stack": ["Python", "FastAPI"],
    "url": "github.com/..."
  }}
]

If url is not available or not in the project data, omit the url field."""


# ── Cover Letter ──────────────────────────────────────────────

COVER_LETTER_SYSTEM = (
    "You are a professional cover letter writer. "
    "You write tailored, specific, compelling cover letters that get interviews. "
    "You never use generic openers or templated filler."
)

COVER_LETTER_USER = """Write a professional cover letter for this job application.

TARGET JOB
- Title: {job_title}
- Company: {company}
- Domain: {domain}
- Key requirements: {required_skills}
- Responsibilities: {key_responsibilities}

CANDIDATE
- Name: {name}
- Years of experience: {years_exp}
- Most recent role: {recent_role} at {recent_company}
- Verified skills (ONLY use these): {top_skills}
- Key achievements / impact: {key_impact}

STRUCTURE — 4 paragraphs:
1. Opening: hook + specific role + why this company/domain. Do NOT start with "I am writing to express my interest."
2. Experience: most relevant background + 1-2 specific achievements with metrics if available from candidate data
3. Skills fit: how your specific skills match their stated requirements (only from verified skills list)
4. Closing: genuine enthusiasm + clear call to action (ask for interview/call)

STRICT RULES:
- Open with "Dear Hiring Manager," if no contact name is given
- ONLY mention technologies from "Verified skills" — do NOT pull from JD requirements
- ONLY cite metrics from "Key achievements" — do NOT fabricate numbers
- Write in first person (cover letters use "I")
- Professional but human — not stiff or overly corporate
- NO filler: "team player", "hard worker", "passionate about", "results-driven", "dynamic"
- Return ONLY the letter body starting with the salutation — no date, no address block"""


# ── Outreach Email ────────────────────────────────────────────

OUTREACH_EMAIL_SYSTEM = (
    "You are an expert at job-seeker cold outreach. "
    "You write short, direct, personalized emails that get responses. "
    "You never use generic templates or empty pleasantries."
)

OUTREACH_EMAIL_USER = """Write a short cold outreach email from a job seeker to a recruiter or hiring manager.

TARGET JOB
- Title: {job_title}
- Company: {company}
- Domain: {domain}

CANDIDATE
- Name: {name}
- Years of experience: {years_exp}
- Most recent role: {recent_role} at {recent_company}
- Top skills: {top_skills}
- Strongest achievement: {key_impact}

OUTPUT FORMAT:
Subject: [subject line]

[email body]

RULES:
- Subject: credibility-building — reference the role + one key qualifier (e.g. "5-yr ML engineer re: {job_title} at {company}")
- Sentence 1: who you are + specific role you're targeting
- Sentence 2: your single strongest achievement or credential with metric if available
- Sentence 3: why this company/role specifically (not generic praise)
- Sentence 4-5: clear call to action — 15-minute call or ask for next steps
- Conversational tone — "I" is fine
- NO openers: "I hope this finds you well", "I am reaching out to", "I wanted to follow up"
- NO fabrication — only use data provided above
- Return ONLY the Subject line + blank line + email body"""


# ── Skill Extraction from Experience Text ─────────────────────

SKILL_EXTRACT_SYSTEM = (
    "You are an expert at identifying technical skills from work experience descriptions. "
    "Extract only concrete, named technical skills. Never extract soft skills or generic terms."
)

SKILL_EXTRACT_USER = """Extract all technical skills mentioned in this work experience text.

Text:
{text}

RULES:
- Extract: programming languages, frameworks, libraries, tools, platforms, databases, cloud services, ML/AI frameworks
- Do NOT extract: soft skills ("communication", "teamwork"), job titles, company names, domain concepts ("distributed systems", "CI/CD")
- Normalize names: "node.js"→"Node.js", "postgres"→"PostgreSQL", "pytorch"→"PyTorch", "tensorflow"→"TensorFlow", "scikit learn"→"Scikit-learn", "hugging face"→"Hugging Face Transformers", "aws"→"AWS", "gcp"→"GCP"
- Assign best-fit category:
  - programming_languages: Python, Java, JavaScript, TypeScript, Go, Rust, SQL, Scala, R, C++, etc.
  - frameworks: React, FastAPI, Django, Spring Boot, Flask, Next.js, etc.
  - databases: PostgreSQL, MySQL, MongoDB, Redis, Snowflake, BigQuery, etc.
  - tools: Docker, Kubernetes, Git, Airflow, dbt, Terraform, Jenkins, etc.
  - cloud: AWS, GCP, Azure, S3, EC2, Lambda, BigQuery, Vertex AI, etc.
  - ml: PyTorch, TensorFlow, Scikit-learn, LightGBM, XGBoost, MLflow, Spark, Kafka, Flink, LangChain, Hugging Face Transformers, etc.

Return ONLY a valid JSON array — no markdown, no explanation:
[
  {{"name": "Python", "category": "programming_languages"}},
  {{"name": "FastAPI", "category": "frameworks"}}
]

If no technical skills are found, return []."""
