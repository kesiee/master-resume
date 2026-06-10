"""
SQLModel database models — source of truth for table structure.
All models live in one file to avoid circular import issues with Relationships.
"""
import uuid
from datetime import datetime, date
from typing import Optional, List

from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Column, DateTime, UniqueConstraint, JSON


# ── Master Resume ─────────────────────────────────────────────

class MasterResume(SQLModel, table=True):
    __tablename__ = "master_resumes"

    id: Optional[uuid.UUID] = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(index=True, nullable=False)
    title: Optional[str] = Field(default=None)
    completeness: float = Field(default=0.0, ge=0.0, le=1.0)
    version: int = Field(default=1)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    sections: List["ResumeSection"] = Relationship(
        back_populates="resume",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )
    experiences: List["Experience"] = Relationship(
        back_populates="resume",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )
    education_entries: List["Education"] = Relationship(
        back_populates="resume",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )
    generated_resumes: List["GeneratedResume"] = Relationship(
        back_populates="master_resume",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


# ── Resume Sections ───────────────────────────────────────────

class ResumeSection(SQLModel, table=True):
    """
    Stores flat sections: personal, skills, projects, certifications, etc.
    Experience and education have their own structured tables.
    Content is flexible JSON — user-defined structure per section type.
    """
    __tablename__ = "resume_sections"
    __table_args__ = (
        # One section of each type per resume
        UniqueConstraint("resume_id", "section_type", name="uq_resume_section_type"),
    )

    id: Optional[uuid.UUID] = Field(default_factory=uuid.uuid4, primary_key=True)
    resume_id: Optional[uuid.UUID] = Field(
        default=None, foreign_key="master_resumes.id", nullable=False, index=True
    )
    section_type: str = Field(nullable=False, index=True)
    content: Optional[dict] = Field(default=None, sa_column=Column(JSON, nullable=False))
    word_count: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    resume: Optional["MasterResume"] = Relationship(back_populates="sections")


# ── Experiences ───────────────────────────────────────────────

class Experience(SQLModel, table=True):
    """
    Individual work experience entries.
    `content` stores rich prose (context, technical, impact, etc.) as JSON.
    """
    __tablename__ = "experiences"

    id: Optional[uuid.UUID] = Field(default_factory=uuid.uuid4, primary_key=True)
    resume_id: Optional[uuid.UUID] = Field(
        default=None, foreign_key="master_resumes.id", nullable=False, index=True
    )
    company: str = Field(nullable=False)
    role: str = Field(nullable=False)
    employment_type: str = Field(nullable=False)   # full-time | part-time | contract | freelance | internship
    location: Optional[dict] = Field(default=None, sa_column=Column(JSON, nullable=False))
    start_date: date = Field(nullable=False)
    end_date: Optional[date] = Field(default=None)
    is_current: bool = Field(default=False)
    content: Optional[dict] = Field(default=None, sa_column=Column(JSON, nullable=False))
    word_count: int = Field(default=0)
    sort_order: int = Field(default=0)   # lower = shown first
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    resume: Optional["MasterResume"] = Relationship(back_populates="experiences")


# ── Education ─────────────────────────────────────────────────

class Education(SQLModel, table=True):
    __tablename__ = "education"

    id: Optional[uuid.UUID] = Field(default_factory=uuid.uuid4, primary_key=True)
    resume_id: Optional[uuid.UUID] = Field(
        default=None, foreign_key="master_resumes.id", nullable=False, index=True
    )
    institution: str = Field(nullable=False)
    degree: str = Field(nullable=False)
    field_of_study: str = Field(nullable=False)
    start_date: date = Field(nullable=False)
    end_date: Optional[date] = Field(default=None)
    gpa: Optional[float] = Field(default=None)
    content: Optional[dict] = Field(default=None, sa_column=Column(JSON))
    sort_order: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    resume: Optional["MasterResume"] = Relationship(back_populates="education_entries")


# ── Generated Resumes ─────────────────────────────────────────

class GeneratedResume(SQLModel, table=True):
    """
    Stores each AI-generated tailored resume version.
    Linked to a master resume. Contains the LLM-generated content and PDF path.
    status: pending | generating | done | failed
    """
    __tablename__ = "generated_resumes"

    id: Optional[uuid.UUID] = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(index=True, nullable=False)
    master_resume_id: Optional[uuid.UUID] = Field(
        default=None, foreign_key="master_resumes.id", nullable=False, index=True
    )
    title: Optional[str] = Field(default=None)
    jd_text: str = Field(nullable=False)
    jd_analysis: Optional[dict] = Field(default_factory=dict, sa_column=Column(JSON))
    generated_content: Optional[dict] = Field(default_factory=dict, sa_column=Column(JSON))
    latex_source: Optional[str] = Field(default=None)
    pdf_path: Optional[str] = Field(default=None)
    status: str = Field(default="pending")  # pending | generating | done | failed
    error_message: Optional[str] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    master_resume: Optional["MasterResume"] = Relationship(back_populates="generated_resumes")


# ── Usage Tracking ────────────────────────────────────────────

class UsageTracking(SQLModel, table=True):
    """
    Records each quota-consuming action for rate limiting and analytics.
    action_type: 'parse_jd' | 'generate_resume' | 'generate_pdf'
    """
    __tablename__ = "usage_tracking"

    id: Optional[uuid.UUID] = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(index=True, nullable=False)
    action_type: str = Field(nullable=False)  # parse_jd | generate_resume | generate_pdf
    extra_data: Optional[dict] = Field(default_factory=dict, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
