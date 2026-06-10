"""
Business logic for all resume operations.
Routes call these functions — no SQL in route handlers.
"""
import uuid
from datetime import datetime
from fastapi import HTTPException
from sqlmodel import Session, select

from app.models.resume import MasterResume, ResumeSection, Experience, Education
from app.schemas.resume import ResumeUpdate
from app.schemas.sections import SectionCreate, SectionUpdate, ExperienceCreate, ExperienceUpdate, EducationCreate, EducationUpdate
from app.services.utils import calculate_word_count, calculate_completeness


# ── Helpers ───────────────────────────────────────────────────

def _refresh_completeness(resume: MasterResume, session: Session) -> None:
    """Recalculate and persist completeness on the resume."""
    resume.completeness = calculate_completeness(
        resume.sections, resume.experiences, resume.education_entries
    )
    resume.updated_at = datetime.utcnow()
    session.add(resume)


def _get_resume_or_404(resume_id: uuid.UUID, user_id: str, session: Session) -> MasterResume:
    """Fetch resume by ID, enforce ownership, or raise 404."""
    resume = session.get(MasterResume, resume_id)
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    if str(resume.user_id) != user_id:
        raise HTTPException(status_code=403, detail="Access denied")
    return resume


# ── Master Resume ─────────────────────────────────────────────

def create_resume(session: Session, user_id: str, title: str = None) -> MasterResume:
    resume = MasterResume(user_id=uuid.UUID(user_id), title=title)
    session.add(resume)
    session.commit()
    session.refresh(resume)
    return resume


def list_resumes(session: Session, user_id: str) -> list[MasterResume]:
    statement = select(MasterResume).where(
        MasterResume.user_id == uuid.UUID(user_id)
    ).order_by(MasterResume.updated_at.desc())
    return list(session.exec(statement).all())


def get_resume(session: Session, resume_id: uuid.UUID, user_id: str) -> MasterResume:
    return _get_resume_or_404(resume_id, user_id, session)


def update_resume(session: Session, resume_id: uuid.UUID, data: ResumeUpdate, user_id: str) -> MasterResume:
    resume = _get_resume_or_404(resume_id, user_id, session)
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(resume, field, value)
    resume.updated_at = datetime.utcnow()
    session.add(resume)
    session.commit()
    session.refresh(resume)
    return resume


def delete_resume(session: Session, resume_id: uuid.UUID, user_id: str) -> None:
    resume = _get_resume_or_404(resume_id, user_id, session)
    session.delete(resume)
    session.commit()


# ── Sections ──────────────────────────────────────────────────

def list_sections(session: Session, resume_id: uuid.UUID, user_id: str) -> list[ResumeSection]:
    _get_resume_or_404(resume_id, user_id, session)
    statement = select(ResumeSection).where(ResumeSection.resume_id == resume_id)
    return list(session.exec(statement).all())


def get_section(
    session: Session, resume_id: uuid.UUID, section_type: str, user_id: str
) -> ResumeSection:
    _get_resume_or_404(resume_id, user_id, session)
    statement = select(ResumeSection).where(
        ResumeSection.resume_id == resume_id,
        ResumeSection.section_type == section_type,
    )
    section = session.exec(statement).first()
    if not section:
        raise HTTPException(status_code=404, detail=f"Section '{section_type}' not found")
    return section


def create_section(
    session: Session, resume_id: uuid.UUID, data: SectionCreate, user_id: str
) -> ResumeSection:
    resume = _get_resume_or_404(resume_id, user_id, session)

    # Check for duplicate section type
    existing = session.exec(
        select(ResumeSection).where(
            ResumeSection.resume_id == resume_id,
            ResumeSection.section_type == data.section_type.value,
        )
    ).first()
    if existing:
        raise HTTPException(
            status_code=409,
            detail=f"Section '{data.section_type}' already exists. Use PUT to update.",
        )

    section = ResumeSection(
        resume_id=resume_id,
        section_type=data.section_type.value,
        content=data.content,
        word_count=calculate_word_count(data.content),
    )
    session.add(section)
    _refresh_completeness(resume, session)
    session.commit()
    session.refresh(section)
    return section


def update_section(
    session: Session,
    resume_id: uuid.UUID,
    section_type: str,
    data: SectionUpdate,
    user_id: str,
) -> ResumeSection:
    resume = _get_resume_or_404(resume_id, user_id, session)

    # Upsert: create section if it doesn't exist yet
    stmt = select(ResumeSection).where(
        ResumeSection.resume_id == resume_id,
        ResumeSection.section_type == section_type,
    )
    section = session.exec(stmt).first()
    if section is None:
        section = ResumeSection(
            resume_id=resume_id,
            section_type=section_type,
        )

    section.content = data.content
    section.word_count = calculate_word_count(data.content)
    section.updated_at = datetime.utcnow()
    session.add(section)
    _refresh_completeness(resume, session)
    session.commit()
    session.refresh(section)
    return section


def delete_section(
    session: Session, resume_id: uuid.UUID, section_type: str, user_id: str
) -> None:
    section = get_section(session, resume_id, section_type, user_id)
    resume = _get_resume_or_404(resume_id, user_id, session)
    session.delete(section)
    _refresh_completeness(resume, session)
    session.commit()


# ── Experiences ───────────────────────────────────────────────

def list_experiences(
    session: Session, resume_id: uuid.UUID, user_id: str
) -> list[Experience]:
    _get_resume_or_404(resume_id, user_id, session)
    statement = select(Experience).where(
        Experience.resume_id == resume_id
    ).order_by(Experience.sort_order, Experience.start_date.desc())
    return list(session.exec(statement).all())


def get_experience(
    session: Session, resume_id: uuid.UUID, exp_id: uuid.UUID, user_id: str
) -> Experience:
    _get_resume_or_404(resume_id, user_id, session)
    exp = session.get(Experience, exp_id)
    if not exp or exp.resume_id != resume_id:
        raise HTTPException(status_code=404, detail="Experience not found")
    return exp


def create_experience(
    session: Session, resume_id: uuid.UUID, data: ExperienceCreate, user_id: str
) -> Experience:
    resume = _get_resume_or_404(resume_id, user_id, session)
    exp = Experience(
        resume_id=resume_id,
        **data.model_dump(),
        word_count=calculate_word_count(data.content),
    )
    session.add(exp)
    _refresh_completeness(resume, session)
    session.commit()
    session.refresh(exp)
    return exp


def update_experience(
    session: Session,
    resume_id: uuid.UUID,
    exp_id: uuid.UUID,
    data: ExperienceUpdate,
    user_id: str,
) -> Experience:
    exp = get_experience(session, resume_id, exp_id, user_id)
    resume = _get_resume_or_404(resume_id, user_id, session)

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(exp, field, value)

    if "content" in update_data:
        exp.word_count = calculate_word_count(exp.content)

    exp.updated_at = datetime.utcnow()
    session.add(exp)
    _refresh_completeness(resume, session)
    session.commit()
    session.refresh(exp)
    return exp


def delete_experience(
    session: Session, resume_id: uuid.UUID, exp_id: uuid.UUID, user_id: str
) -> None:
    exp = get_experience(session, resume_id, exp_id, user_id)
    resume = _get_resume_or_404(resume_id, user_id, session)
    session.delete(exp)
    _refresh_completeness(resume, session)
    session.commit()


# ── Education ─────────────────────────────────────────────────

def list_education(
    session: Session, resume_id: uuid.UUID, user_id: str
) -> list[Education]:
    _get_resume_or_404(resume_id, user_id, session)
    statement = select(Education).where(
        Education.resume_id == resume_id
    ).order_by(Education.sort_order, Education.start_date.desc())
    return list(session.exec(statement).all())


def get_education_entry(
    session: Session, resume_id: uuid.UUID, edu_id: uuid.UUID, user_id: str
) -> Education:
    _get_resume_or_404(resume_id, user_id, session)
    edu = session.get(Education, edu_id)
    if not edu or edu.resume_id != resume_id:
        raise HTTPException(status_code=404, detail="Education entry not found")
    return edu


def create_education(
    session: Session, resume_id: uuid.UUID, data: EducationCreate, user_id: str
) -> Education:
    resume = _get_resume_or_404(resume_id, user_id, session)
    edu = Education(
        resume_id=resume_id,
        **data.model_dump(),
    )
    session.add(edu)
    _refresh_completeness(resume, session)
    session.commit()
    session.refresh(edu)
    return edu


def update_education(
    session: Session,
    resume_id: uuid.UUID,
    edu_id: uuid.UUID,
    data: EducationUpdate,
    user_id: str,
) -> Education:
    edu = get_education_entry(session, resume_id, edu_id, user_id)
    resume = _get_resume_or_404(resume_id, user_id, session)

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(edu, field, value)

    edu.updated_at = datetime.utcnow()
    session.add(edu)
    _refresh_completeness(resume, session)
    session.commit()
    session.refresh(edu)
    return edu


def delete_education(
    session: Session, resume_id: uuid.UUID, edu_id: uuid.UUID, user_id: str
) -> None:
    edu = get_education_entry(session, resume_id, edu_id, user_id)
    resume = _get_resume_or_404(resume_id, user_id, session)
    session.delete(edu)
    _refresh_completeness(resume, session)
    session.commit()
