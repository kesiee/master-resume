from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.config import settings
from app.core.database import create_db_and_tables
from app.routes import auth, resumes, sections, experiences, education
from app.routes import generate

# Rate limiter (shared across all routes via app.state)
limiter = Limiter(key_func=get_remote_address, default_limits=[f"{settings.RATE_LIMIT_PER_MINUTE}/minute"])

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Backend API for the Resume Tailoring SaaS. Phase 1: Core CRUD + Auth. Phase 2: LLM generation + PDF.",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# ── Middleware ────────────────────────────────────────────────
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Startup / Shutdown ────────────────────────────────────────
@app.on_event("startup")
async def on_startup() -> None:
    # Creates tables if they don't exist (dev convenience).
    # In production, rely solely on Alembic migrations.
    if settings.ENVIRONMENT == "development":
        create_db_and_tables()

    # Warm up Redis connection (non-fatal if unavailable)
    try:
        from app.core.redis import get_redis
        await get_redis()
    except Exception:
        pass


@app.on_event("shutdown")
async def on_shutdown() -> None:
    try:
        from app.core.redis import close_redis
        await close_redis()
    except Exception:
        pass


# ── Health ────────────────────────────────────────────────────
@app.get("/health", tags=["Health"], summary="Health check")
def health_check():
    return {"status": "ok", "environment": settings.ENVIRONMENT, "version": "1.0.0"}


# ── Routers ───────────────────────────────────────────────────
prefix = settings.API_V1_PREFIX

app.include_router(auth.router, prefix=prefix, tags=["Auth"])
app.include_router(resumes.router, prefix=prefix, tags=["Resumes"])
app.include_router(sections.router, prefix=prefix, tags=["Sections"])
app.include_router(experiences.router, prefix=prefix, tags=["Experiences"])
app.include_router(education.router, prefix=prefix, tags=["Education"])
app.include_router(generate.router, prefix=prefix, tags=["Generation"])
