"""
Central configuration — all tunable values live here.
Change behavior via .env, no code changes needed.
"""
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Any


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ── Application ───────────────────────────────────────────
    APP_NAME: str = "Resume Tailoring API"
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"

    # ── Database ──────────────────────────────────────────────
    DATABASE_URL: str  # postgresql://...

    # ── Supabase ──────────────────────────────────────────────
    SUPABASE_URL: str
    SUPABASE_ANON_KEY: str
    SUPABASE_SERVICE_KEY: str

    # ── CORS ──────────────────────────────────────────────────
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:5500",
        "http://127.0.0.1:5500",
    ]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: Any) -> list[str]:
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    # ── Groq LLM ──────────────────────────────────────────────
    GROQ_API_KEY: str = ""
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"
    LLM_MODEL_PRIMARY: str = "llama-3.3-70b-versatile"   # quality generations
    LLM_MODEL_FAST: str = "llama-3.1-8b-instant"          # JD parsing, quick calls
    LLM_TIMEOUT_SECONDS: int = 60

    # ── Redis ─────────────────────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379"

    # ── PDF / LaTeX ───────────────────────────────────────────
    PDF_OUTPUT_DIR: str = "/tmp/resume_pdfs"
    TECTONIC_PATH: str = "tectonic"

    # ── Quota (generation limits) ─────────────────────────────
    FREE_MONTHLY_LIMIT: int = 3
    PRO_WEEKLY_LIMIT: int = 25
    PRO_MONTHLY_LIMIT: int = 100

    # ── Pro users (comma-separated Supabase user UUIDs) ───────
    # Grants pro plan limits without Stripe. Remove when billing is live.
    # Example: PRO_USER_IDS=uuid1,uuid2
    PRO_USER_IDS: str = ""

    @property
    def pro_user_id_set(self) -> set[str]:
        """Parsed set of pro user UUID strings for O(1) lookup."""
        return {uid.strip() for uid in self.PRO_USER_IDS.split(",") if uid.strip()}

    # ── Rate Limiting ─────────────────────────────────────────
    RATE_LIMIT_PER_MINUTE: int = 60

    # ── Completeness Weights (must sum to 100) ────────────────
    # Adjust these to change how completeness is scored.
    # Summary intentionally excluded — generated on-demand via LLM.
    COMPLETENESS_WEIGHTS: dict[str, int] = {
        "personal": 5,
        "experience": 35,
        "education": 10,
        "skills": 20,
        "projects": 10,
        "publications": 5,
        "certifications": 5,
        "leadership": 3,
        "volunteer": 2,
        "languages": 2,
        "interests": 1,
        "coursework": 1,
        "honors": 1,
    }

    # ── Optimal Word Counts per Section ──────────────────────
    # At or above these counts = 100% score for that section.
    # Below = proportional credit.
    OPTIMAL_WORDS: dict[str, int] = {
        "personal": 30,
        "experience": 400,   # per-experience aggregate
        "education": 50,
        "skills": 100,
        "projects": 150,
        "publications": 80,
        "certifications": 40,
        "leadership": 80,
        "volunteer": 60,
        "languages": 30,
        "interests": 30,
        "coursework": 50,
        "honors": 40,
    }


settings = Settings()
