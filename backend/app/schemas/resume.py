"""
Pydantic request/response schemas for Master Resumes.
Separate from SQLModel DB models to decouple API contract from DB structure.
"""
import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.schemas.sections import SectionResponse, ExperienceResponse, EducationResponse


# ── Resume Schemas ────────────────────────────────────────────

class ResumeCreate(BaseModel):
    """Request body for creating a new master resume."""
    title: Optional[str] = Field(default=None, max_length=200)


class ResumeUpdate(BaseModel):
    """Request body for updating resume metadata."""
    title: Optional[str] = Field(default=None, max_length=200)
    version: Optional[int] = None


class ResumeResponse(BaseModel):
    """Response schema for a master resume (without nested data)."""
    id: uuid.UUID
    user_id: uuid.UUID
    title: Optional[str] = None
    completeness: float
    version: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ResumeDetailResponse(BaseModel):
    """Full resume response including all sections, experiences, education."""
    id: uuid.UUID
    user_id: uuid.UUID
    title: Optional[str] = None
    completeness: float
    version: int
    created_at: datetime
    updated_at: datetime
    sections: list[SectionResponse] = []
    experiences: list[ExperienceResponse] = []
    education_entries: list[EducationResponse] = []

    model_config = {"from_attributes": True}
