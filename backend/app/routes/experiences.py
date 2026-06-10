import uuid
from fastapi import APIRouter, Depends, status
from sqlmodel import Session

from app.core.auth import get_current_user
from app.core.database import get_session
from app.schemas.sections import ExperienceCreate, ExperienceUpdate, ExperienceResponse
from app.services import resume as svc

router = APIRouter(prefix="/resumes/{resume_id}/experiences")


@router.get("/", response_model=list[ExperienceResponse], summary="List all work experiences")
def list_experiences(
    resume_id: uuid.UUID,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    return svc.list_experiences(session, resume_id, current_user["id"])


@router.post(
    "/",
    response_model=ExperienceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add a work experience",
)
def create_experience(
    resume_id: uuid.UUID,
    body: ExperienceCreate,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    return svc.create_experience(session, resume_id, body, current_user["id"])


@router.get(
    "/{exp_id}",
    response_model=ExperienceResponse,
    summary="Get a specific work experience",
)
def get_experience(
    resume_id: uuid.UUID,
    exp_id: uuid.UUID,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    return svc.get_experience(session, resume_id, exp_id, current_user["id"])


@router.put(
    "/{exp_id}",
    response_model=ExperienceResponse,
    summary="Update a work experience (partial update supported)",
)
def update_experience(
    resume_id: uuid.UUID,
    exp_id: uuid.UUID,
    body: ExperienceUpdate,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    return svc.update_experience(session, resume_id, exp_id, body, current_user["id"])


@router.delete(
    "/{exp_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a work experience",
)
def delete_experience(
    resume_id: uuid.UUID,
    exp_id: uuid.UUID,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    svc.delete_experience(session, resume_id, exp_id, current_user["id"])
