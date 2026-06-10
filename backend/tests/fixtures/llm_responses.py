"""
Mock LLM responses for tests.
Use these to test without making real API calls to Groq.
"""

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
    "education_requirement": None,
}

MOCK_GENERATED_CONTENT = {
    "personal": {
        "name": "Alex Chen",
        "email": "alex@example.com",
        "phone": "+1-555-0100",
        "location": "San Francisco, CA",
        "linkedin": "linkedin.com/in/alexchen",
        "github": "github.com/alexchen",
    },
    "summary": (
        "Senior backend engineer with 6 years building payment infrastructure in Python and Go. "
        "Led redesign of fraud detection system at Stripe, reducing false positives by 34%. "
        "Deep expertise in distributed systems and PostgreSQL at scale."
    ),
    "experience": [
        {
            "company": "Stripe",
            "role": "Senior Software Engineer",
            "start_date": "2021-01",
            "end_date": None,
            "is_current": True,
            "location": "San Francisco, CA",
            "bullets": [
                "Redesigned idempotency key system using Redis distributed locks, eliminating key collisions and preventing $800K/year in duplicate charges",
                "Led Project Atlas unifying 5 internal payment APIs, reducing new integration time from 3 months to 2 weeks",
                "Implemented ML-based fraud scoring with <5ms latency overhead, reducing false positives by 34%",
                "Architected multi-region failover for payment gateway achieving 99.97% uptime",
                "Mentored 3 junior engineers through technical growth plans; 2 promoted to senior level",
            ],
        }
    ],
    "skills": {
        "programming_languages": ["Python", "Go"],
        "databases": ["PostgreSQL", "Redis"],
        "tools": ["Docker", "Kubernetes"],
        "cloud": ["GCP"],
    },
    "education": [
        {
            "institution": "MIT",
            "degree": "BS Computer Science",
            "field": "Computer Science",
            "graduation_year": "2018",
        }
    ],
    "projects": [
        {
            "name": "PayTrace",
            "description": "Open-source distributed tracing library for payment workflows with OpenTelemetry support",
            "tech_stack": ["Python", "gRPC"],
            "url": "github.com/alexchen/paytrace",
        }
    ],
}

MOCK_SUMMARY = MOCK_GENERATED_CONTENT["summary"]
MOCK_BULLETS = MOCK_GENERATED_CONTENT["experience"][0]["bullets"]
MOCK_SKILLS = MOCK_GENERATED_CONTENT["skills"]
MOCK_PROJECTS = MOCK_GENERATED_CONTENT["projects"]
