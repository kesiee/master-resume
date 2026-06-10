"""
Pydantic schemas for Resume Sections, Experiences, and Education.
"""
import uuid
from datetime import datetime, date
from typing import Optional, Any
from enum import Enum

from pydantic import BaseModel, Field, model_validator


# ── Section Type Enum ─────────────────────────────────────────

class SectionType(str, Enum):
    """Valid section types for resume_sections table.
    Note: 'summary' is excluded — generated on-demand by LLM.
    Note: 'experience' and 'education' have dedicated tables.
    """
    PERSONAL = "personal"
    SKILLS = "skills"
    PROJECTS = "projects"
    PUBLICATIONS = "publications"
    CERTIFICATIONS = "certifications"
    LEADERSHIP = "leadership"
    VOLUNTEER = "volunteer"
    COURSEWORK = "coursework"
    HONORS = "honors"
    AFFILIATIONS = "affiliations"
    LANGUAGES = "languages"
    INTERESTS = "interests"


# ── Section Schemas ───────────────────────────────────────────

class SectionCreate(BaseModel):
    section_type: SectionType
    content: dict[str, Any] = Field(default_factory=dict)


class SectionUpdate(BaseModel):
    content: dict[str, Any]


class SectionResponse(BaseModel):
    id: uuid.UUID
    resume_id: uuid.UUID
    section_type: str
    content: dict[str, Any]
    word_count: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ── Experience Schemas ────────────────────────────────────────

EMPLOYMENT_TYPES = {"full-time", "part-time", "contract", "freelance", "internship"}


class LocationSchema(BaseModel):
    city: str
    state: Optional[str] = None
    country: str = "US"
    remote: bool = False


class ExperienceCreate(BaseModel):
    company: str = Field(..., min_length=1, max_length=200)
    role: str = Field(..., min_length=1, max_length=200)
    employment_type: str = Field(..., description="full-time | part-time | contract | freelance | internship")
    location: dict[str, Any] = Field(default_factory=dict)
    start_date: date
    end_date: Optional[date] = None
    is_current: bool = False
    content: dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Rich prose content. Suggested keys: context, day_to_day, "
            "technical, projects, skills_developed, impact"
        ),
    )
    sort_order: int = 0

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date and self.start_date and self.end_date < self.start_date:
            raise ValueError("end_date must be after start_date")
        if self.is_current and self.end_date:
            raise ValueError("is_current=True cannot have an end_date")
        return self

    @model_validator(mode="after")
    def validate_employment_type(self):
        if self.employment_type not in EMPLOYMENT_TYPES:
            raise ValueError(f"employment_type must be one of: {', '.join(EMPLOYMENT_TYPES)}")
        return self


class ExperienceUpdate(BaseModel):
    company: Optional[str] = Field(default=None, min_length=1, max_length=200)
    role: Optional[str] = Field(default=None, min_length=1, max_length=200)
    employment_type: Optional[str] = None
    location: Optional[dict[str, Any]] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_current: Optional[bool] = None
    content: Optional[dict[str, Any]] = None
    sort_order: Optional[int] = None


class ExperienceResponse(BaseModel):
    id: uuid.UUID
    resume_id: uuid.UUID
    company: str
    role: str
    employment_type: str
    location: dict[str, Any]
    start_date: date
    end_date: Optional[date]
    is_current: bool
    content: dict[str, Any]
    word_count: int
    sort_order: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ── Education Schemas ─────────────────────────────────────────

class EducationCreate(BaseModel):
    institution: str = Field(..., min_length=1, max_length=200)
    degree: str = Field(..., min_length=1, max_length=200)
    field_of_study: str = Field(..., min_length=1, max_length=200)
    start_date: date
    end_date: Optional[date] = None
    gpa: Optional[float] = Field(default=None, ge=0.0, le=4.0)
    content: dict[str, Any] = Field(default_factory=dict)
    sort_order: int = 0

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date and self.start_date and self.end_date < self.start_date:
            raise ValueError("end_date must be after start_date")
        return self


class EducationUpdate(BaseModel):
    institution: Optional[str] = Field(default=None, min_length=1, max_length=200)
    degree: Optional[str] = Field(default=None, min_length=1, max_length=200)
    field_of_study: Optional[str] = Field(default=None, min_length=1, max_length=200)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    gpa: Optional[float] = Field(default=None, ge=0.0, le=4.0)
    content: Optional[dict[str, Any]] = None
    sort_order: Optional[int] = None


class EducationResponse(BaseModel):
    id: uuid.UUID
    resume_id: uuid.UUID
    institution: str
    degree: str
    field_of_study: str
    start_date: date
    end_date: Optional[date]
    gpa: Optional[float]
    content: dict[str, Any]
    sort_order: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
