import uuid
from fastapi import APIRouter, Depends, status
from sqlmodel import Session

from app.core.auth import get_current_user
from app.core.database import get_session
from app.schemas.sections import EducationCreate, EducationUpdate, EducationResponse
from app.services import resume as svc

router = APIRouter(prefix="/resumes/{resume_id}/education")


@router.get("/", response_model=list[EducationResponse], summary="List all education entries")
def list_education(
    resume_id: uuid.UUID,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    return svc.list_education(session, resume_id, current_user["id"])


@router.post(
    "/",
    response_model=EducationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add an education entry",
)
def create_education(
    resume_id: uuid.UUID,
    body: EducationCreate,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    return svc.create_education(session, resume_id, body, current_user["id"])


@router.get(
    "/{edu_id}",
    response_model=EducationResponse,
    summary="Get a specific education entry",
)
def get_education(
    resume_id: uuid.UUID,
    edu_id: uuid.UUID,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    return svc.get_education_entry(session, resume_id, edu_id, current_user["id"])


@router.put(
    "/{edu_id}",
    response_model=EducationResponse,
    summary="Update an education entry",
)
def update_education(
    resume_id: uuid.UUID,
    edu_id: uuid.UUID,
    body: EducationUpdate,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    return svc.update_education(session, resume_id, edu_id, body, current_user["id"])


@router.delete(
    "/{edu_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an education entry",
)
def delete_education(
    resume_id: uuid.UUID,
    edu_id: uuid.UUID,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    svc.delete_education(session, resume_id, edu_id, current_user["id"])
