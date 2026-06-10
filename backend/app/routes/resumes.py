import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlmodel import Session

from app.core.auth import get_current_user
from app.core.database import get_session
from app.models.resume import MasterResume
from app.schemas.resume import ResumeCreate, ResumeResponse, ResumeDetailResponse, ResumeUpdate
from app.services import resume as svc

router = APIRouter(prefix="/resumes")


@router.post(
    "/",
    response_model=ResumeResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new (empty) master resume",
)
def create_resume(
    body: ResumeCreate = ResumeCreate(),
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    return svc.create_resume(session, current_user["id"], title=body.title)


@router.get(
    "/",
    response_model=list[ResumeResponse],
    summary="List all master resumes for the current user",
)
def list_resumes(
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    return svc.list_resumes(session, current_user["id"])


@router.get(
    "/{resume_id}",
    response_model=ResumeDetailResponse,
    summary="Get a single resume with all sections, experiences, and education",
)
def get_resume(
    resume_id: uuid.UUID,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    return svc.get_resume(session, resume_id, current_user["id"])


@router.put(
    "/{resume_id}",
    response_model=ResumeResponse,
    summary="Update resume metadata (title, version)",
)
def update_resume(
    resume_id: uuid.UUID,
    body: ResumeUpdate,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    return svc.update_resume(session, resume_id, body, current_user["id"])


@router.delete(
    "/{resume_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a master resume and all its data",
)
def delete_resume(
    resume_id: uuid.UUID,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    svc.delete_resume(session, resume_id, current_user["id"])


class SuggestSkillsRequest(BaseModel):
    text: str = Field(..., min_length=10, max_length=5000)


@router.post(
    "/{resume_id}/suggest-skills",
    summary="Extract technical skills from freeform experience text",
)
async def suggest_skills(
    resume_id: uuid.UUID,
    body: SuggestSkillsRequest,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    """
    Uses the fast LLM to extract technical skill names + categories from
    freeform experience prose (technical, projects, skills_used fields).
    Returns [{name, category}] — deduplication against existing skills
    happens on the frontend before adding.
    """
    resume = session.get(MasterResume, resume_id)
    if not resume or str(resume.user_id) != current_user["id"]:
        raise HTTPException(status_code=404, detail="Resume not found")

    from app.services.llm import LLMService
    skills = await LLMService().extract_skills_from_text(body.text)
    return {"skills": skills}
