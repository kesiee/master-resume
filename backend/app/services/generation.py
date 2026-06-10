"""
Resume generation orchestration service.
Handles quota checking, background generation pipeline, and status updates.
"""
import asyncio
import uuid
import logging
from datetime import datetime, date
from typing import Optional

from fastapi import HTTPException
from sqlmodel import Session, select

from app.config import settings
from app.models.resume import GeneratedResume, MasterResume, UsageTracking

logger = logging.getLogger(__name__)


# ── Master Resume Data Loading ────────────────────────────────

def get_full_resume(
    session: Session, resume_id: uuid.UUID, user_id: uuid.UUID
) -> dict:
    """
    Load a master resume with all related data into a dict for the LLM pipeline.
    Returns a structured dict matching the shape expected by LLMService.generate_resume().
    """
    resume = session.get(MasterResume, resume_id)
    if not resume or resume.user_id != user_id:
        raise HTTPException(status_code=404, detail="Master resume not found")

    # Build sections dict keyed by section_type
    sections_dict: dict = {}
    for section in resume.sections:
        sections_dict[section.section_type] = {
            "id": str(section.id),
            "section_type": section.section_type,
            "content": section.content or {},
            "word_count": section.word_count,
        }

    # Build experiences list — most recent first (by start_date descending)
    experiences_list = [
        {
            "id": str(exp.id),
            "company": exp.company,
            "role": exp.role,
            "employment_type": exp.employment_type,
            "location": exp.location or {},
            "start_date": exp.start_date,
            "end_date": exp.end_date,
            "is_current": exp.is_current,
            "content": exp.content or {},
            "word_count": exp.word_count,
            "sort_order": exp.sort_order,
        }
        for exp in sorted(
            resume.experiences,
            key=lambda e: -(e.start_date.toordinal() if e.start_date else 0),
        )
    ]

    # Build education list
    education_list = [
        {
            "id": str(edu.id),
            "institution": edu.institution,
            "degree": edu.degree,
            "field_of_study": edu.field_of_study,
            "start_date": edu.start_date,
            "end_date": edu.end_date,
            "gpa": edu.gpa,
            "content": edu.content or {},
        }
        for edu in sorted(
            resume.education_entries,
            key=lambda e: (e.sort_order, -(e.start_date.toordinal() if e.start_date else 0)),
        )
    ]

    return {
        "resume_id": str(resume.id),
        "title": resume.title,
        "sections": sections_dict,
        "experiences": experiences_list,
        "education": education_list,
    }


# ── Quota ─────────────────────────────────────────────────────

async def check_quota(user_id: uuid.UUID, session: Session) -> dict:
    """
    Return quota status for a user.
    Does NOT raise — callers decide whether to block based on generations_remaining.
    """
    is_pro = str(user_id) in settings.pro_user_id_set

    # Pro users have no restrictions — skip DB count entirely
    if is_pro:
        return {
            "plan": "pro",
            "generations_this_month": 0,
            "monthly_limit": None,
            "generations_remaining": 999999,
        }

    today = date.today()
    month_start = today.replace(day=1)
    month_start_dt = datetime.combine(month_start, datetime.min.time())

    stmt = select(UsageTracking).where(
        UsageTracking.user_id == user_id,
        UsageTracking.action_type == "generate_resume",
        UsageTracking.created_at >= month_start_dt,
    )
    count = len(session.exec(stmt).all())

    return {
        "plan": "free",
        "generations_this_month": count,
        "monthly_limit": settings.FREE_MONTHLY_LIMIT,
        "generations_remaining": max(0, settings.FREE_MONTHLY_LIMIT - count),
    }


# ── Generation Entry Point ────────────────────────────────────

async def start_generation(
    user_id: uuid.UUID,
    master_resume_id: uuid.UUID,
    jd_text: str,
    title: Optional[str],
    session: Session,
) -> GeneratedResume:
    """
    Create a GeneratedResume record, track usage, kick off background generation.
    Returns immediately with status='pending'.
    """
    # Check quota
    quota = await check_quota(user_id, session)
    if quota["generations_remaining"] <= 0:
        raise HTTPException(
            status_code=402,
            detail=f"Monthly generation quota exceeded ({quota['monthly_limit']} generations/month on free plan)",
        )

    # Verify master resume exists and belongs to user
    resume = session.get(MasterResume, master_resume_id)
    if not resume or resume.user_id != user_id:
        raise HTTPException(status_code=404, detail="Master resume not found")

    # Create generation record
    gen = GeneratedResume(
        user_id=user_id,
        master_resume_id=master_resume_id,
        title=title or f"Generated {datetime.utcnow().strftime('%Y-%m-%d')}",
        jd_text=jd_text,
        status="pending",
        jd_analysis={},
        generated_content={},
    )
    session.add(gen)

    # Track usage immediately (debit quota)
    session.add(UsageTracking(
        user_id=user_id,
        action_type="generate_resume",
        extra_data={"master_resume_id": str(master_resume_id)},
    ))

    session.commit()
    session.refresh(gen)

    # Kick off background generation (non-blocking)
    asyncio.create_task(
        _run_generation(gen.id, jd_text, master_resume_id, user_id)
    )

    return gen


# ── Background Generation Pipeline ───────────────────────────

async def _run_generation(
    gen_id: uuid.UUID,
    jd_text: str,
    master_resume_id: uuid.UUID,
    user_id: uuid.UUID,
) -> None:
    """
    Background task: run the full LLM pipeline and update the GeneratedResume record.
    Uses a fresh DB session (not the request session, which may be closed).
    """
    from app.core.database import engine
    from sqlmodel import Session as SyncSession
    from app.services.llm import LLMService

    with SyncSession(engine) as session:
        gen = session.get(GeneratedResume, gen_id)
        if not gen:
            logger.error("Generation record %s not found — cannot run pipeline", gen_id)
            return

        try:
            # Update status to generating
            gen.status = "generating"
            gen.updated_at = datetime.utcnow()
            session.add(gen)
            session.commit()

            llm = LLMService()

            # Step 1: Parse job description
            logger.info("Parsing JD for generation %s", gen_id)
            jd_analysis = await llm.parse_job_description(jd_text)
            gen.jd_analysis = jd_analysis
            session.add(gen)
            session.commit()

            # Step 2: Load full master resume data
            logger.info("Loading master resume %s", master_resume_id)
            master_data = get_full_resume(session, master_resume_id, user_id)

            # Step 3: Generate tailored content
            logger.info("Generating tailored content for generation %s", gen_id)
            generated_content = await llm.generate_resume(master_data, jd_analysis)

            gen.generated_content = generated_content
            gen.status = "done"
            gen.updated_at = datetime.utcnow()
            session.add(gen)
            session.commit()

            logger.info("Generation %s completed successfully", gen_id)

        except HTTPException:
            # Resume not found or access denied mid-generation
            gen.status = "failed"
            gen.error_message = "Master resume not accessible during generation"
            gen.updated_at = datetime.utcnow()
            session.add(gen)
            session.commit()
            logger.error("Generation %s failed: resume access error", gen_id)

        except Exception as exc:
            logger.exception("Generation %s failed with unexpected error", gen_id)
            gen.status = "failed"
            gen.error_message = str(exc)[:500]
            gen.updated_at = datetime.utcnow()
            session.add(gen)
            session.commit()
