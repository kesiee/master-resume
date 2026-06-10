"""
Integration tests: end-to-end flow without hitting real external services.
LLM is mocked. Auth is mocked. DB is SQLite.
"""
import pytest

JD_TEXT = (
    "Senior Backend Engineer — Payments. "
    "Required: Python, PostgreSQL, Redis, Docker. "
    "5+ years experience. "
    "Build distributed payment systems at scale. "
    "Lead code reviews and mentor junior engineers. "
) * 3


@pytest.mark.integration
class TestFullResumeFlow:
    """Create a master resume, fill sections, trigger generation."""

    def test_create_fill_and_generate(self, client, auth_headers, mock_llm):
        # Step 1: Create master resume
        resume_resp = client.post(
            "/api/v1/resumes/",
            headers=auth_headers,
            json={"title": "My SWE Resume"},
        )
        assert resume_resp.status_code == 201
        resume_id = resume_resp.json()["id"]
        assert resume_resp.json()["title"] == "My SWE Resume"

        # Step 2: Add personal info section
        personal_resp = client.put(
            f"/api/v1/resumes/{resume_id}/sections/personal",
            headers=auth_headers,
            json={
                "content": {
                    "name": "Alex Chen",
                    "email": "alex@example.com",
                    "phone": "+1-555-0100",
                    "linkedin": "linkedin.com/in/alexchen",
                }
            },
        )
        assert personal_resp.status_code == 200

        # Step 3: Add an experience entry
        exp_resp = client.post(
            f"/api/v1/resumes/{resume_id}/experiences/",
            headers=auth_headers,
            json={
                "company": "Stripe",
                "role": "Senior Engineer",
                "employment_type": "full-time",
                "location": {"city": "San Francisco", "state": "CA", "country": "US", "remote": False},
                "start_date": "2021-01-01",
                "is_current": True,
                "content": {
                    "context": "Payments infrastructure at Stripe processing $1T+ annually.",
                    "technical": "Python, Go, PostgreSQL, Redis. 500K req/min.",
                    "impact": "Reduced p99 latency from 340ms to 45ms. Saved $800K/year.",
                    "projects": "Redesigned idempotency system. Led Project Atlas.",
                    "skills_used": "Python: async services. PostgreSQL: sharding. Redis: distributed locks.",
                },
            },
        )
        assert exp_resp.status_code == 201

        # Step 4: Check completeness increased
        resume_data = client.get(
            f"/api/v1/resumes/{resume_id}", headers=auth_headers
        ).json()
        assert resume_data["completeness"] > 0.0

        # Step 5: Generate tailored resume
        gen_resp = client.post(
            "/api/v1/generate/resume",
            headers=auth_headers,
            json={
                "master_resume_id": resume_id,
                "jd_text": JD_TEXT,
                "title": "Senior Engineer @ TestCo",
            },
        )
        assert gen_resp.status_code == 202
        gen_id = gen_resp.json()["id"]
        assert gen_resp.json()["status"] == "pending"

        # Step 6: Check quota decremented
        quota = client.get("/api/v1/generate/quota", headers=auth_headers).json()
        assert quota["generations_this_month"] >= 1

        # Step 7: Status endpoint is reachable
        status_resp = client.get(
            f"/api/v1/generate/{gen_id}/status", headers=auth_headers
        )
        assert status_resp.status_code == 200

    def test_list_and_delete_resume(self, client, auth_headers):
        # Create
        r = client.post(
            "/api/v1/resumes/", headers=auth_headers, json={"title": "Delete Me"}
        )
        assert r.status_code == 201
        resume_id = r.json()["id"]

        # Appears in list
        lst = client.get("/api/v1/resumes/", headers=auth_headers).json()
        ids = [item["id"] for item in lst]
        assert resume_id in ids

        # Delete
        del_resp = client.delete(
            f"/api/v1/resumes/{resume_id}", headers=auth_headers
        )
        assert del_resp.status_code == 204

        # Gone from list
        lst2 = client.get("/api/v1/resumes/", headers=auth_headers).json()
        ids2 = [item["id"] for item in lst2]
        assert resume_id not in ids2
