"""
Sample resume JSONB content for tests.
"""
from datetime import date

SAMPLE_PERSONAL_CONTENT = {
    "name": "Test User",
    "email": "test@example.com",
    "phone": "+1-555-0100",
    "location": "San Francisco, CA",
    "linkedin": "linkedin.com/in/testuser",
    "github": "github.com/testuser",
}

SAMPLE_EXPERIENCE_CONTENT = {
    "context": "B2B SaaS company building analytics platform for enterprise clients. Team of 8 engineers.",
    "day_to_day": "Design and implement data pipeline features. Lead code reviews. Oncall rotation 1 week/month.",
    "technical": "Python 3.11, PostgreSQL, Redis, dbt, Airflow. Processing 100M events/day on GCP.",
    "projects": (
        "Built real-time data pipeline reducing report generation from 2 hours to 4 seconds using "
        "Apache Flink and BigQuery. Led migration from monolith to microservices over 12 months."
    ),
    "skills_used": (
        "Python for all backend services. PostgreSQL for OLTP with advanced indexing. "
        "Redis for caching and job queues. dbt for transformation layer."
    ),
    "impact": (
        "Pipeline project reduced customer churn by 15% by enabling real-time dashboards. "
        "Microservices migration enabled 10x scaling without architecture changes."
    ),
}

SAMPLE_SKILLS_CONTENT = {
    "skills": [
        {
            "name": "Python",
            "category": "programming_languages",
            "proficiency": "expert",
            "years": 6,
            "context": "Primary language for all backend work. Used for APIs, data pipelines, and ML tooling.",
        },
        {
            "name": "PostgreSQL",
            "category": "databases",
            "proficiency": "advanced",
            "years": 4,
            "context": "Production database in every role. Strong on indexing, JSONB, and migrations.",
        },
        {
            "name": "Redis",
            "category": "databases",
            "proficiency": "working",
            "years": 3,
            "context": "Used for caching, distributed locking, and job queues.",
        },
        {
            "name": "Docker",
            "category": "tools",
            "proficiency": "working",
            "years": 3,
            "context": "All services containerized. Comfortable with multi-stage builds and compose.",
        },
    ]
}

SAMPLE_LOCATION = {
    "city": "San Francisco",
    "state": "CA",
    "country": "US",
    "remote": False,
}

EXPERIENCE_START_DATE = date(2021, 1, 1)
EDUCATION_START_DATE = date(2014, 9, 1)
EDUCATION_END_DATE = date(2018, 5, 1)
