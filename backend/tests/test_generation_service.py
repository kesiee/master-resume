"""
Tests for generation service functions (get_full_resume, check_quota).
No LLM calls; uses in-memory SQLite via conftest fixtures.
"""
import uuid
import pytest
from datetime import date

from app.services.generation import get_full_resume, check_quota


class TestGetFullResume:
    def test_returns_correct_shape(self, session, test_resume):
        result = get_full_resume(session, test_resume.id, test_resume.user_id)
        assert result["resume_id"] == str(test_resume.id)
        assert result["title"] == test_resume.title
        assert "sections" in result
        assert "experiences" in result
        assert "education" in result

    def test_includes_section_content(self, session, test_resume, test_section):
        result = get_full_resume(session, test_resume.id, test_resume.user_id)
        assert "personal" in result["sections"]
        assert result["sections"]["personal"]["content"] is not None

    def test_includes_experience(self, session, test_resume, test_experience):
        result = get_full_resume(session, test_resume.id, test_resume.user_id)
        assert len(result["experiences"]) == 1
        exp = result["experiences"][0]
        assert exp["company"] == "Acme Corp"
        assert exp["role"] == "Senior Engineer"

    def test_includes_education(self, session, test_resume, test_education):
        result = get_full_resume(session, test_resume.id, test_resume.user_id)
        assert len(result["education"]) == 1
        edu = result["education"][0]
        assert edu["institution"] == "State University"
        assert edu["degree"] == "BS"

    def test_wrong_user_raises_404(self, session, test_resume):
        from fastapi import HTTPException
        other_user = uuid.uuid4()
        with pytest.raises(HTTPException) as exc:
            get_full_resume(session, test_resume.id, other_user)
        assert exc.value.status_code == 404

    def test_nonexistent_resume_raises_404(self, session, test_resume):
        from fastapi import HTTPException
        with pytest.raises(HTTPException) as exc:
            get_full_resume(session, uuid.uuid4(), test_resume.user_id)
        assert exc.value.status_code == 404

    def test_experiences_sorted_by_sort_order(self, session, test_resume):
        from app.models.resume import Experience
        exp1 = Experience(
            resume_id=test_resume.id,
            company="Old Co",
            role="Junior Dev",
            employment_type="full-time",
            start_date=date(2015, 1, 1),
            end_date=date(2018, 1, 1),
            is_current=False,
            sort_order=1,
        )
        exp2 = Experience(
            resume_id=test_resume.id,
            company="New Co",
            role="Senior Dev",
            employment_type="full-time",
            start_date=date(2019, 1, 1),
            is_current=True,
            sort_order=0,
        )
        session.add(exp1)
        session.add(exp2)
        session.commit()

        result = get_full_resume(session, test_resume.id, test_resume.user_id)
        companies = [e["company"] for e in result["experiences"]]
        assert companies.index("New Co") < companies.index("Old Co")


class TestCheckQuota:
    @pytest.mark.asyncio
    async def test_free_plan_defaults(self, session, test_resume):
        result = await check_quota(test_resume.user_id, session)
        assert result["plan"] == "free"
        assert result["monthly_limit"] > 0
        assert "generations_this_month" in result
        assert "generations_remaining" in result

    @pytest.mark.asyncio
    async def test_no_usage_means_full_quota(self, session, test_resume):
        result = await check_quota(test_resume.user_id, session)
        assert result["generations_this_month"] == 0
        assert result["generations_remaining"] == result["monthly_limit"]
