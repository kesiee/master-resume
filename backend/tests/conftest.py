"""
Pytest fixtures.
Uses an in-memory SQLite database so tests run without a real Supabase connection.
Auth is mocked — no real JWTs needed.
"""
import uuid
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.main import app
from app.core.database import get_session
from app.core.auth import get_current_user

# ── Test database (SQLite in-memory) ─────────────────────────

TEST_USER_ID = str(uuid.uuid4())
TEST_USER = {"id": TEST_USER_ID, "email": "test@example.com"}


@pytest.fixture(name="engine")
def engine_fixture():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    yield engine
    SQLModel.metadata.drop_all(engine)


@pytest.fixture(name="session")
def session_fixture(engine):
    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(session):
    """Test client with DB and auth both mocked."""

    def override_session():
        yield session

    def override_auth():
        return TEST_USER

    app.dependency_overrides[get_session] = override_session
    app.dependency_overrides[get_current_user] = override_auth

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


@pytest.fixture(name="unauthed_client")
def unauthed_client_fixture(session):
    """Test client where auth always returns 401 (no auth override)."""
    from fastapi import HTTPException

    def override_session():
        yield session

    def override_auth_fail():
        raise HTTPException(status_code=401, detail="Not authenticated")

    app.dependency_overrides[get_session] = override_session
    app.dependency_overrides[get_current_user] = override_auth_fail

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()


@pytest.fixture(name="auth_headers")
def auth_headers_fixture():
    """Fake auth headers — auth is mocked so value doesn't matter."""
    return {"Authorization": "Bearer fake-test-token"}


# ── Resume Fixtures ───────────────────────────────────────────

@pytest.fixture(name="test_resume")
def test_resume_fixture(session):
    """A master resume owned by TEST_USER."""
    from app.models.resume import MasterResume
    resume = MasterResume(
        user_id=uuid.UUID(TEST_USER_ID),
        title="Test Resume",
    )
    session.add(resume)
    session.commit()
    session.refresh(resume)
    return resume


@pytest.fixture(name="test_experience")
def test_experience_fixture(session, test_resume):
    """A test experience entry with full content."""
    from app.models.resume import Experience
    from datetime import date
    from tests.fixtures.resume_data import SAMPLE_EXPERIENCE_CONTENT, SAMPLE_LOCATION

    exp = Experience(
        resume_id=test_resume.id,
        company="Acme Corp",
        role="Senior Engineer",
        employment_type="full-time",
        location=SAMPLE_LOCATION,
        start_date=date(2020, 1, 1),
        is_current=True,
        content=SAMPLE_EXPERIENCE_CONTENT,
        word_count=120,
        sort_order=0,
    )
    session.add(exp)
    session.commit()
    session.refresh(exp)
    return exp


@pytest.fixture(name="test_education")
def test_education_fixture(session, test_resume):
    """A test education entry."""
    from app.models.resume import Education
    from datetime import date

    edu = Education(
        resume_id=test_resume.id,
        institution="State University",
        degree="BS",
        field_of_study="Computer Science",
        start_date=date(2014, 9, 1),
        end_date=date(2018, 5, 1),
        gpa=3.7,
        content={
            "achievements": "Dean's List (2015-2018). GPA: 3.7.",
            "relevant_coursework": "Distributed Systems, Algorithms, Database Systems.",
        },
        sort_order=0,
    )
    session.add(edu)
    session.commit()
    session.refresh(edu)
    return edu


@pytest.fixture(name="test_section")
def test_section_fixture(session, test_resume):
    """A personal info section."""
    from app.models.resume import ResumeSection
    from tests.fixtures.resume_data import SAMPLE_PERSONAL_CONTENT

    sec = ResumeSection(
        resume_id=test_resume.id,
        section_type="personal",
        content=SAMPLE_PERSONAL_CONTENT,
        word_count=8,
    )
    session.add(sec)
    session.commit()
    session.refresh(sec)
    return sec


@pytest.fixture(name="test_generated_resume")
def test_generated_resume_fixture(session, test_resume):
    """A completed generated resume with mock content."""
    from app.models.resume import GeneratedResume
    from tests.fixtures.llm_responses import MOCK_JD_ANALYSIS, MOCK_GENERATED_CONTENT

    gen = GeneratedResume(
        user_id=uuid.UUID(TEST_USER_ID),
        master_resume_id=test_resume.id,
        title="Senior Engineer @ TestCo",
        jd_text="Senior Backend Engineer. Python required. PostgreSQL. " * 5,
        jd_analysis=MOCK_JD_ANALYSIS,
        generated_content=MOCK_GENERATED_CONTENT,
        status="done",
    )
    session.add(gen)
    session.commit()
    session.refresh(gen)
    return gen


# ── LLM Mock ─────────────────────────────────────────────────

@pytest.fixture(name="mock_llm")
def mock_llm_fixture(monkeypatch):
    """
    Patch LLMService so tests never hit the real Groq API.
    Returns the mock class instance.
    """
    from tests.fixtures.llm_responses import (
        MOCK_JD_ANALYSIS, MOCK_GENERATED_CONTENT,
        MOCK_SUMMARY, MOCK_BULLETS, MOCK_SKILLS, MOCK_PROJECTS,
    )

    class MockLLMService:
        async def parse_job_description(self, jd_text: str) -> dict:
            return MOCK_JD_ANALYSIS

        async def generate_resume(self, master_data: dict, jd_analysis: dict) -> dict:
            return MOCK_GENERATED_CONTENT

        async def generate_summary(self, jd: dict, master: dict) -> str:
            return MOCK_SUMMARY

        async def generate_experience_bullets(
            self, exp: dict, jd: dict, num_bullets: int = 4
        ) -> list:
            return MOCK_BULLETS[:num_bullets]

        async def prioritize_skills(self, master: dict, jd: dict) -> dict:
            return MOCK_SKILLS

        async def select_projects(self, master: dict, jd: dict) -> list:
            return MOCK_PROJECTS

    mock = MockLLMService()

    # Patch wherever LLMService is instantiated
    # Note: app.services.generation imports LLMService lazily inside _run_generation(),
    # so we patch the source module (app.services.llm) and the route module.
    monkeypatch.setattr("app.routes.generate.LLMService", lambda: mock)
    monkeypatch.setattr("app.services.llm.LLMService", MockLLMService)

    return mock
