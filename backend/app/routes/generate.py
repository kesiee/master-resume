"""
Generation routes — LLM-powered resume generation pipeline.
Endpoints: parse-jd, start generation, status polling, PDF rendering, quota.
"""
import uuid
import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field
from sqlmodel import Session, select

from app.core.auth import get_current_user
from app.core.database import get_session
from app.models.resume import GeneratedResume
from app.services.generation import start_generation, check_quota
from app.services.llm import LLMService
from app.services.pdf import PDFService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/generate", tags=["Generation"])


# ── Request/Response Models ───────────────────────────────────

class ParseJDRequest(BaseModel):
    jd_text: str = Field(..., min_length=50, max_length=15000)


class GenerateResumeRequest(BaseModel):
    master_resume_id: uuid.UUID
    jd_text: str = Field(..., min_length=50, max_length=15000)
    title: str = Field(default="")


class UpdateContentRequest(BaseModel):
    generated_content: dict


class GenerationStatusResponse(BaseModel):
    id: str
    status: str
    error: Optional[str] = None


class GenerateResumeResponse(BaseModel):
    id: str
    status: str


# ── Endpoints ─────────────────────────────────────────────────

@router.post("/parse-jd", summary="Parse a job description into structured fields")
async def parse_job_description(
    req: ParseJDRequest,
    user=Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """
    Parse a raw job description text and extract structured fields:
    title, seniority, required_skills, preferred_skills, etc.
    """
    llm = LLMService()
    result = await llm.parse_job_description(req.jd_text)
    return result


@router.post("/resume", status_code=202, response_model=GenerateResumeResponse,
             summary="Start async resume generation")
async def generate_resume(
    req: GenerateResumeRequest,
    user=Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """
    Start a resume generation pipeline. Returns immediately with status=pending.
    Poll GET /generate/{id}/status to track progress.
    Returns 402 if monthly quota is exceeded.
    """
    gen = await start_generation(
        user_id=uuid.UUID(user["id"]),
        master_resume_id=req.master_resume_id,
        jd_text=req.jd_text,
        title=req.title or None,
        session=session,
    )
    return {"id": str(gen.id), "status": gen.status}


@router.get("/quota", summary="Get current user's quota status")
async def get_quota(
    user=Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """Returns quota status: plan, monthly limit, usage, remaining."""
    return await check_quota(uuid.UUID(user["id"]), session)


@router.get("", summary="List user's generated resumes")
def list_generated_resumes(
    master_resume_id: Optional[uuid.UUID] = None,
    user=Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """List all generated resumes for the current user, optionally filtered by master_resume_id."""
    stmt = select(GeneratedResume).where(
        GeneratedResume.user_id == uuid.UUID(user["id"])
    )
    if master_resume_id:
        stmt = stmt.where(GeneratedResume.master_resume_id == master_resume_id)
    stmt = stmt.order_by(GeneratedResume.created_at.desc())
    return session.exec(stmt).all()


@router.get("/{gen_id}/status", response_model=GenerationStatusResponse,
            summary="Poll generation status")
def get_generation_status(
    gen_id: uuid.UUID,
    user=Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """
    Poll the status of a generation job.
    status: pending | generating | done | failed
    """
    gen = session.get(GeneratedResume, gen_id)
    if not gen or str(gen.user_id) != user["id"]:
        raise HTTPException(status_code=404, detail="Generated resume not found")
    return {"id": str(gen.id), "status": gen.status, "error": gen.error_message}


@router.get("/{gen_id}", summary="Get a generated resume with full content")
def get_generated_resume(
    gen_id: uuid.UUID,
    user=Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """Returns the full GeneratedResume record including generated_content."""
    gen = session.get(GeneratedResume, gen_id)
    if not gen or str(gen.user_id) != user["id"]:
        raise HTTPException(status_code=404, detail="Generated resume not found")
    return gen


@router.put("/{gen_id}/content", summary="Save edited generated resume content")
def update_generated_content(
    gen_id: uuid.UUID,
    req: UpdateContentRequest,
    user=Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """
    Persist user edits to the generated resume content (summary, bullets,
    cover letter, outreach email, etc.).
    The next PDF render will use this updated content.
    """
    gen = session.get(GeneratedResume, gen_id)
    if not gen or str(gen.user_id) != user["id"]:
        raise HTTPException(status_code=404, detail="Generated resume not found")
    if gen.status != "done":
        raise HTTPException(
            status_code=400,
            detail="Can only edit completed generations (status must be 'done')",
        )
    gen.generated_content = req.generated_content
    gen.updated_at = datetime.utcnow()
    session.add(gen)
    session.commit()
    return {"id": str(gen.id), "status": gen.status}


@router.post("/{gen_id}/regenerate-bullets/{exp_index}", summary="Re-generate bullets for one experience entry")
async def regenerate_bullets(
    gen_id: uuid.UUID,
    exp_index: int,
    user=Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """
    Re-run bullet generation for a single experience entry (0-based index) using
    the stored jd_analysis and the current master resume data. Returns the new bullets.
    """
    from app.services.generation import get_full_resume

    gen = session.get(GeneratedResume, gen_id)
    if not gen or str(gen.user_id) != user["id"]:
        raise HTTPException(status_code=404, detail="Generated resume not found")
    if gen.status != "done":
        raise HTTPException(status_code=400, detail="Generation not complete (status must be 'done')")

    jd_analysis = gen.jd_analysis or {}
    master_data = get_full_resume(session, gen.master_resume_id, uuid.UUID(user["id"]))
    experiences = master_data.get("experiences", [])

    if exp_index < 0 or exp_index >= len(experiences):
        raise HTTPException(status_code=404, detail=f"Experience index {exp_index} not found")

    exp = experiences[exp_index]
    llm = LLMService()
    bullets = await llm.generate_experience_bullets(
        exp, jd_analysis,
        num_bullets=llm._bullet_count(exp.get("role", ""), is_recent=(exp_index == 0)),
    )

    # Persist new bullets into stored generated_content
    content = dict(gen.generated_content or {})
    existing_exps = content.get("experience", [])
    if exp_index < len(existing_exps):
        existing_exps[exp_index]["bullets"] = bullets

    gen.generated_content = content
    gen.updated_at = datetime.utcnow()
    session.add(gen)
    session.commit()
    return {"bullets": bullets}


@router.get("/{gen_id}/html-preview", summary="Return raw HTML that WeasyPrint will render (debug)")
async def get_html_preview(
    gen_id: uuid.UUID,
    user=Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """Returns the raw HTML string so you can open it in a browser and compare to the PDF."""
    from fastapi.responses import HTMLResponse
    from app.services.html_template import render_html
    gen = session.get(GeneratedResume, gen_id)
    if not gen or str(gen.user_id) != user["id"]:
        raise HTTPException(status_code=404, detail="Generated resume not found")
    html = render_html(gen.generated_content or {})
    return HTMLResponse(content=html)


@router.post("/{gen_id}/pdf", summary="Render PDF from a completed generated resume")
async def generate_pdf(
    gen_id: uuid.UUID,
    user=Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """
    Renders the generated resume to PDF using tectonic LaTeX.
    Requires status=done.
    Returns the PDF as a file download.
    """
    gen = session.get(GeneratedResume, gen_id)
    if not gen or str(gen.user_id) != user["id"]:
        raise HTTPException(status_code=404, detail="Generated resume not found")
    if gen.status != "done":
        raise HTTPException(
            status_code=400,
            detail=f"Resume not ready for PDF (status: {gen.status}). Wait for status=done.",
        )

    pdf_svc = PDFService()
    pdf_path = await pdf_svc.render(gen)

    # Persist the PDF path
    gen.pdf_path = pdf_path
    session.add(gen)
    session.commit()

    title_slug = (gen.title or "resume").replace(" ", "_").replace("/", "-")[:50]
    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename=f"{title_slug}.pdf",
    )


@router.post("/{gen_id}/cover-letter-pdf", summary="Render cover letter PDF")
async def generate_cover_letter_pdf(
    gen_id: uuid.UUID,
    user=Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """Renders the cover letter section to PDF using WeasyPrint."""
    gen = session.get(GeneratedResume, gen_id)
    if not gen or str(gen.user_id) != user["id"]:
        raise HTTPException(status_code=404, detail="Generated resume not found")
    if gen.status != "done":
        raise HTTPException(status_code=400, detail="Resume not ready (status != done)")

    from app.services.html_template import render_cover_letter_html
    import weasyprint

    html = render_cover_letter_html(gen.generated_content or {})
    title_slug = (gen.title or "cover_letter").replace(" ", "_").replace("/", "-")[:50]

    try:
        pdf_bytes = weasyprint.HTML(string=html).write_pdf()
    except Exception as exc:
        logger.error("WeasyPrint cover letter failed for %s: %s", gen_id, exc)
        raise HTTPException(status_code=500, detail=f"PDF rendering failed: {exc}")

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{title_slug}_cover_letter.pdf"'},
    )
