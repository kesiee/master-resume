"""
Tests for the generation API endpoints.
LLM is mocked — no real Groq API calls.
"""
import uuid
import pytest


JD_TEXT = "Senior Python Engineer. Required: Python 3.11, PostgreSQL, Redis, Docker. " * 5


class TestParseJD:
    def test_parse_valid_jd(self, client, auth_headers, mock_llm):
        resp = client.post(
            "/api/v1/generate/parse-jd",
            headers=auth_headers,
            json={"jd_text": JD_TEXT},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "title" in data
        assert "required_skills" in data
        assert isinstance(data["required_skills"], list)
        assert "seniority" in data

    def test_parse_jd_too_short(self, client, auth_headers):
        resp = client.post(
            "/api/v1/generate/parse-jd",
            headers=auth_headers,
            json={"jd_text": "short"},
        )
        assert resp.status_code == 422  # Pydantic validation error

    def test_parse_jd_requires_auth(self, unauthed_client):
        resp = unauthed_client.post(
            "/api/v1/generate/parse-jd",
            json={"jd_text": JD_TEXT},
        )
        assert resp.status_code == 401


class TestGenerateResume:
    def test_generate_creates_pending_record(
        self, client, auth_headers, test_resume, mock_llm
    ):
        resp = client.post(
            "/api/v1/generate/resume",
            headers=auth_headers,
            json={
                "master_resume_id": str(test_resume.id),
                "jd_text": JD_TEXT,
                "title": "Test Generation",
            },
        )
        assert resp.status_code == 202
        data = resp.json()
        assert data["status"] == "pending"
        assert "id" in data
        assert uuid.UUID(data["id"])  # valid UUID

    def test_generate_nonexistent_resume_returns_404(
        self, client, auth_headers, mock_llm
    ):
        resp = client.post(
            "/api/v1/generate/resume",
            headers=auth_headers,
            json={
                "master_resume_id": str(uuid.uuid4()),  # does not exist
                "jd_text": JD_TEXT,
            },
        )
        assert resp.status_code == 404

    def test_generate_requires_auth(self, unauthed_client, test_resume):
        resp = unauthed_client.post(
            "/api/v1/generate/resume",
            json={
                "master_resume_id": str(test_resume.id),
                "jd_text": JD_TEXT,
            },
        )
        assert resp.status_code == 401

    def test_generate_uses_quota(
        self, client, auth_headers, test_resume, mock_llm, session
    ):
        """Each generation should track a usage record."""
        from app.models.resume import UsageTracking
        from sqlmodel import select

        before_count = len(
            session.exec(
                select(UsageTracking).where(
                    UsageTracking.action_type == "generate_resume"
                )
            ).all()
        )

        client.post(
            "/api/v1/generate/resume",
            headers=auth_headers,
            json={
                "master_resume_id": str(test_resume.id),
                "jd_text": JD_TEXT,
            },
        )

        session.expire_all()
        after_count = len(
            session.exec(
                select(UsageTracking).where(
                    UsageTracking.action_type == "generate_resume"
                )
            ).all()
        )
        assert after_count == before_count + 1


class TestGenerationStatus:
    def test_get_status_of_pending_generation(
        self, client, auth_headers, test_resume, mock_llm
    ):
        # Create a generation
        create_resp = client.post(
            "/api/v1/generate/resume",
            headers=auth_headers,
            json={
                "master_resume_id": str(test_resume.id),
                "jd_text": JD_TEXT,
            },
        )
        assert create_resp.status_code == 202
        gen_id = create_resp.json()["id"]

        # Poll status
        status_resp = client.get(
            f"/api/v1/generate/{gen_id}/status",
            headers=auth_headers,
        )
        assert status_resp.status_code == 200
        status_data = status_resp.json()
        assert "status" in status_data
        assert status_data["status"] in ("pending", "generating", "done", "failed")

    def test_status_of_nonexistent_generation_returns_404(
        self, client, auth_headers
    ):
        resp = client.get(
            f"/api/v1/generate/{uuid.uuid4()}/status",
            headers=auth_headers,
        )
        assert resp.status_code == 404

    def test_get_full_generated_resume(
        self, client, auth_headers, test_generated_resume
    ):
        resp = client.get(
            f"/api/v1/generate/{test_generated_resume.id}",
            headers=auth_headers,
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "done"
        assert "generated_content" in data
        assert "jd_analysis" in data

    def test_list_generated_resumes(
        self, client, auth_headers, test_generated_resume
    ):
        resp = client.get("/api/v1/generate", headers=auth_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)
        assert len(resp.json()) >= 1

    def test_list_filter_by_master_resume_id(
        self, client, auth_headers, test_resume, test_generated_resume
    ):
        resp = client.get(
            f"/api/v1/generate?master_resume_id={test_resume.id}",
            headers=auth_headers,
        )
        assert resp.status_code == 200
        results = resp.json()
        for item in results:
            assert item["master_resume_id"] == str(test_resume.id)


class TestQuota:
    def test_quota_returns_correct_structure(self, client, auth_headers):
        resp = client.get("/api/v1/generate/quota", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "monthly_limit" in data
        assert "generations_remaining" in data
        assert "generations_this_month" in data
        assert "plan" in data
        assert data["plan"] == "free"
        assert data["monthly_limit"] == 3

    def test_quota_decrements_after_generation(
        self, client, auth_headers, test_resume, mock_llm
    ):
        before = client.get("/api/v1/generate/quota", headers=auth_headers).json()

        client.post(
            "/api/v1/generate/resume",
            headers=auth_headers,
            json={
                "master_resume_id": str(test_resume.id),
                "jd_text": JD_TEXT,
            },
        )

        after = client.get("/api/v1/generate/quota", headers=auth_headers).json()
        assert after["generations_this_month"] == before["generations_this_month"] + 1
        assert after["generations_remaining"] == before["generations_remaining"] - 1

    def test_quota_exceeded_returns_402(
        self, client, auth_headers, test_resume, mock_llm, session
    ):
        """After FREE_MONTHLY_LIMIT generations, next one should return 402."""
        from app.models.resume import UsageTracking
        from datetime import datetime
        import uuid as _uuid

        # Directly insert usage records to exceed the limit
        for _ in range(3):  # FREE_MONTHLY_LIMIT = 3
            session.add(UsageTracking(
                user_id=_uuid.UUID(str(test_resume.user_id)),
                action_type="generate_resume",
                metadata={},
            ))
        session.commit()

        resp = client.post(
            "/api/v1/generate/resume",
            headers=auth_headers,
            json={
                "master_resume_id": str(test_resume.id),
                "jd_text": JD_TEXT,
            },
        )
        assert resp.status_code == 402


class TestPDF:
    def test_pdf_requires_done_status(
        self, client, auth_headers, session, test_resume
    ):
        """Attempting PDF on a pending/generating generation should return 400."""
        from app.models.resume import GeneratedResume
        import uuid as _uuid

        gen = GeneratedResume(
            user_id=_uuid.UUID(str(test_resume.user_id)),
            master_resume_id=test_resume.id,
            jd_text="test jd text here",
            status="pending",
            jd_analysis={},
            generated_content={},
        )
        session.add(gen)
        session.commit()

        resp = client.post(
            f"/api/v1/generate/{gen.id}/pdf",
            headers=auth_headers,
        )
        assert resp.status_code == 400

    def test_pdf_requires_auth(self, unauthed_client, test_generated_resume):
        resp = unauthed_client.post(f"/api/v1/generate/{test_generated_resume.id}/pdf")
        assert resp.status_code == 401

    def test_pdf_other_users_generation_returns_404(
        self, client, session, test_resume
    ):
        """A generation owned by a different user should return 404."""
        from app.models.resume import GeneratedResume
        import uuid as _uuid

        other_user_id = _uuid.uuid4()
        gen = GeneratedResume(
            user_id=other_user_id,
            master_resume_id=test_resume.id,
            jd_text="test jd",
            status="done",
            jd_analysis={},
            generated_content={},
        )
        session.add(gen)
        session.commit()

        resp = client.post(
            f"/api/v1/generate/{gen.id}/pdf",
            headers={"Authorization": "Bearer fake-token"},
        )
        assert resp.status_code == 404
