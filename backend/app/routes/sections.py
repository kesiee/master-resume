import uuid
from fastapi import APIRouter, Depends, status
from sqlmodel import Session

from app.core.auth import get_current_user
from app.core.database import get_session
from app.schemas.sections import SectionCreate, SectionUpdate, SectionResponse
from app.services import resume as svc

router = APIRouter(prefix="/resumes/{resume_id}/sections")


@router.get(
    "/",
    response_model=list[SectionResponse],
    summary="List all sections for a resume",
)
def list_sections(
    resume_id: uuid.UUID,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    return svc.list_sections(session, resume_id, current_user["id"])


@router.get(
    "/{section_type}",
    response_model=SectionResponse,
    summary="Get a specific section by type",
)
def get_section(
    resume_id: uuid.UUID,
    section_type: str,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    return svc.get_section(session, resume_id, section_type, current_user["id"])


@router.post(
    "/",
    response_model=SectionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new section (one per type per resume)",
)
def create_section(
    resume_id: uuid.UUID,
    body: SectionCreate,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    return svc.create_section(session, resume_id, body, current_user["id"])


@router.put(
    "/{section_type}",
    response_model=SectionResponse,
    summary="Replace a section's content",
)
def update_section(
    resume_id: uuid.UUID,
    section_type: str,
    body: SectionUpdate,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    return svc.update_section(session, resume_id, section_type, body, current_user["id"])


@router.delete(
    "/{section_type}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a section",
)
def delete_section(
    resume_id: uuid.UUID,
    section_type: str,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    svc.delete_section(session, resume_id, section_type, current_user["id"])
