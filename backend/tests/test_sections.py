"""Tests for sections, experiences, and education endpoints."""
import pytest
import uuid
from fastapi.testclient import TestClient


# ── Fixtures ──────────────────────────────────────────────────

@pytest.fixture
def resume_id(client: TestClient, auth_headers):
    resp = client.post("/api/v1/resumes/", headers=auth_headers)
    return resp.json()["id"]


# ── Section Tests ─────────────────────────────────────────────

def test_create_personal_section(client: TestClient, auth_headers, resume_id):
    resp = client.post(
        f"/api/v1/resumes/{resume_id}/sections/",
        headers=auth_headers,
        json={
            "section_type": "personal",
            "content": {
                "full_name": "KC Smith",
                "email": "kc@example.com",
                "phone": "+1-555-555-5555",
                "location": {"city": "Atlanta", "state": "GA", "country": "US"},
            },
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["section_type"] == "personal"
    assert data["word_count"] > 0


def test_duplicate_section_returns_409(client: TestClient, auth_headers, resume_id):
    payload = {"section_type": "skills", "content": {"tools": ["Python"]}}
    client.post(f"/api/v1/resumes/{resume_id}/sections/", headers=auth_headers, json=payload)
    resp = client.post(f"/api/v1/resumes/{resume_id}/sections/", headers=auth_headers, json=payload)
    assert resp.status_code == 409


def test_update_section(client: TestClient, auth_headers, resume_id):
    client.post(
        f"/api/v1/resumes/{resume_id}/sections/",
        headers=auth_headers,
        json={"section_type": "skills", "content": {"tools": ["Python"]}},
    )

    resp = client.put(
        f"/api/v1/resumes/{resume_id}/sections/skills",
        headers=auth_headers,
        json={"content": {"tools": ["Python", "FastAPI", "PostgreSQL"]}},
    )
    assert resp.status_code == 200
    assert resp.json()["word_count"] > 1


def test_delete_section(client: TestClient, auth_headers, resume_id):
    client.post(
        f"/api/v1/resumes/{resume_id}/sections/",
        headers=auth_headers,
        json={"section_type": "projects", "content": {"projects": []}},
    )

    del_resp = client.delete(
        f"/api/v1/resumes/{resume_id}/sections/projects", headers=auth_headers
    )
    assert del_resp.status_code == 204

    get_resp = client.get(
        f"/api/v1/resumes/{resume_id}/sections/projects", headers=auth_headers
    )
    assert get_resp.status_code == 404


def test_get_section_not_found(client: TestClient, auth_headers, resume_id):
    resp = client.get(
        f"/api/v1/resumes/{resume_id}/sections/honors", headers=auth_headers
    )
    assert resp.status_code == 404


def test_list_sections(client: TestClient, auth_headers, resume_id):
    client.post(
        f"/api/v1/resumes/{resume_id}/sections/",
        headers=auth_headers,
        json={"section_type": "personal", "content": {"full_name": "KC"}},
    )
    client.post(
        f"/api/v1/resumes/{resume_id}/sections/",
        headers=auth_headers,
        json={"section_type": "skills", "content": {"tools": ["Python"]}},
    )

    resp = client.get(f"/api/v1/resumes/{resume_id}/sections/", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_get_single_section(client: TestClient, auth_headers, resume_id):
    client.post(
        f"/api/v1/resumes/{resume_id}/sections/",
        headers=auth_headers,
        json={"section_type": "personal", "content": {"full_name": "KC"}},
    )

    resp = client.get(
        f"/api/v1/resumes/{resume_id}/sections/personal", headers=auth_headers
    )
    assert resp.status_code == 200
    assert resp.json()["section_type"] == "personal"


# ── Experience Tests ──────────────────────────────────────────

EXPERIENCE_PAYLOAD = {
    "company": "Acme Corp",
    "role": "Senior ML Engineer",
    "employment_type": "full-time",
    "location": {"city": "Atlanta", "state": "GA", "country": "US"},
    "start_date": "2021-06-01",
    "end_date": "2023-12-31",
    "is_current": False,
    "content": {
        "context": "Series A startup building forecasting tools.",
        "technical": "Python, XGBoost, PostgreSQL, FastAPI.",
        "impact": "Reduced forecast error by 18%, saving $200K annually.",
    },
}


def test_create_experience(client: TestClient, auth_headers, resume_id):
    resp = client.post(
        f"/api/v1/resumes/{resume_id}/experiences/",
        headers=auth_headers,
        json=EXPERIENCE_PAYLOAD,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["company"] == "Acme Corp"
    assert data["word_count"] > 0


def test_experience_end_before_start_rejected(client: TestClient, auth_headers, resume_id):
    bad = {**EXPERIENCE_PAYLOAD, "start_date": "2023-01-01", "end_date": "2022-01-01"}
    resp = client.post(
        f"/api/v1/resumes/{resume_id}/experiences/", headers=auth_headers, json=bad
    )
    assert resp.status_code == 422


def test_list_experiences(client: TestClient, auth_headers, resume_id):
    client.post(f"/api/v1/resumes/{resume_id}/experiences/", headers=auth_headers, json=EXPERIENCE_PAYLOAD)
    client.post(f"/api/v1/resumes/{resume_id}/experiences/", headers=auth_headers, json={**EXPERIENCE_PAYLOAD, "company": "Beta Inc"})

    resp = client.get(f"/api/v1/resumes/{resume_id}/experiences/", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_get_single_experience(client: TestClient, auth_headers, resume_id):
    create_resp = client.post(
        f"/api/v1/resumes/{resume_id}/experiences/", headers=auth_headers, json=EXPERIENCE_PAYLOAD
    )
    exp_id = create_resp.json()["id"]

    resp = client.get(
        f"/api/v1/resumes/{resume_id}/experiences/{exp_id}", headers=auth_headers
    )
    assert resp.status_code == 200
    assert resp.json()["company"] == "Acme Corp"


def test_get_experience_not_found(client: TestClient, auth_headers, resume_id):
    import uuid
    resp = client.get(
        f"/api/v1/resumes/{resume_id}/experiences/{uuid.uuid4()}", headers=auth_headers
    )
    assert resp.status_code == 404


def test_update_experience(client: TestClient, auth_headers, resume_id):
    create_resp = client.post(
        f"/api/v1/resumes/{resume_id}/experiences/", headers=auth_headers, json=EXPERIENCE_PAYLOAD
    )
    exp_id = create_resp.json()["id"]

    resp = client.put(
        f"/api/v1/resumes/{resume_id}/experiences/{exp_id}",
        headers=auth_headers,
        json={"role": "Principal ML Engineer"},
    )
    assert resp.status_code == 200
    assert resp.json()["role"] == "Principal ML Engineer"
    assert resp.json()["company"] == "Acme Corp"  # unchanged


def test_update_experience_content_recalculates_word_count(client: TestClient, auth_headers, resume_id):
    create_resp = client.post(
        f"/api/v1/resumes/{resume_id}/experiences/", headers=auth_headers, json=EXPERIENCE_PAYLOAD
    )
    exp_id = create_resp.json()["id"]
    original_wc = create_resp.json()["word_count"]

    resp = client.put(
        f"/api/v1/resumes/{resume_id}/experiences/{exp_id}",
        headers=auth_headers,
        json={"content": {"impact": "one two three four five six seven eight nine ten"}},
    )
    assert resp.status_code == 200
    assert resp.json()["word_count"] != original_wc


def test_delete_experience(client: TestClient, auth_headers, resume_id):
    create_resp = client.post(
        f"/api/v1/resumes/{resume_id}/experiences/", headers=auth_headers, json=EXPERIENCE_PAYLOAD
    )
    exp_id = create_resp.json()["id"]

    del_resp = client.delete(
        f"/api/v1/resumes/{resume_id}/experiences/{exp_id}", headers=auth_headers
    )
    assert del_resp.status_code == 204

    get_resp = client.get(
        f"/api/v1/resumes/{resume_id}/experiences/{exp_id}", headers=auth_headers
    )
    assert get_resp.status_code == 404


# ── Education Tests ───────────────────────────────────────────

EDUCATION_PAYLOAD = {
    "institution": "Georgia Tech",
    "degree": "Bachelor of Science",
    "field_of_study": "Computer Science",
    "start_date": "2015-08-01",
    "end_date": "2019-05-31",
    "gpa": 3.8,
    "content": {"notes": "Focus on machine learning and databases."},
}


def test_create_education(client: TestClient, auth_headers, resume_id):
    resp = client.post(
        f"/api/v1/resumes/{resume_id}/education/", headers=auth_headers, json=EDUCATION_PAYLOAD
    )
    assert resp.status_code == 201
    assert resp.json()["institution"] == "Georgia Tech"


def test_education_end_before_start_rejected(client: TestClient, auth_headers, resume_id):
    bad = {**EDUCATION_PAYLOAD, "start_date": "2020-01-01", "end_date": "2019-01-01"}
    resp = client.post(
        f"/api/v1/resumes/{resume_id}/education/", headers=auth_headers, json=bad
    )
    assert resp.status_code == 422


def test_get_single_education(client: TestClient, auth_headers, resume_id):
    create_resp = client.post(
        f"/api/v1/resumes/{resume_id}/education/", headers=auth_headers, json=EDUCATION_PAYLOAD
    )
    edu_id = create_resp.json()["id"]

    resp = client.get(
        f"/api/v1/resumes/{resume_id}/education/{edu_id}", headers=auth_headers
    )
    assert resp.status_code == 200
    assert resp.json()["institution"] == "Georgia Tech"


def test_get_education_not_found(client: TestClient, auth_headers, resume_id):
    import uuid
    resp = client.get(
        f"/api/v1/resumes/{resume_id}/education/{uuid.uuid4()}", headers=auth_headers
    )
    assert resp.status_code == 404


def test_update_education(client: TestClient, auth_headers, resume_id):
    create_resp = client.post(
        f"/api/v1/resumes/{resume_id}/education/", headers=auth_headers, json=EDUCATION_PAYLOAD
    )
    edu_id = create_resp.json()["id"]

    resp = client.put(
        f"/api/v1/resumes/{resume_id}/education/{edu_id}",
        headers=auth_headers,
        json={"gpa": 3.9, "degree": "Master of Science"},
    )
    assert resp.status_code == 200
    assert resp.json()["gpa"] == 3.9
    assert resp.json()["degree"] == "Master of Science"
    assert resp.json()["institution"] == "Georgia Tech"  # unchanged


def test_delete_education(client: TestClient, auth_headers, resume_id):
    create_resp = client.post(
        f"/api/v1/resumes/{resume_id}/education/", headers=auth_headers, json=EDUCATION_PAYLOAD
    )
    edu_id = create_resp.json()["id"]

    del_resp = client.delete(
        f"/api/v1/resumes/{resume_id}/education/{edu_id}", headers=auth_headers
    )
    assert del_resp.status_code == 204

    get_resp = client.get(
        f"/api/v1/resumes/{resume_id}/education/{edu_id}", headers=auth_headers
    )
    assert get_resp.status_code == 404


def test_completeness_includes_education(client: TestClient, auth_headers, resume_id):
    client.post(
        f"/api/v1/resumes/{resume_id}/education/", headers=auth_headers, json=EDUCATION_PAYLOAD
    )
    resp = client.get(f"/api/v1/resumes/{resume_id}", headers=auth_headers)
    assert resp.json()["completeness"] > 0.0


# ── Word Count Tests ──────────────────────────────────────────

def test_word_count_calculation():
    from app.services.utils import calculate_word_count

    content = {
        "technical": "Python FastAPI PostgreSQL",
        "impact": "Reduced error by 18 percent",
        "nested": {"detail": "Three words here"},
        "list_field": ["word1", "word2 word3"],
    }
    count = calculate_word_count(content)
    assert count == 3 + 5 + 3 + 1 + 2  # = 14
