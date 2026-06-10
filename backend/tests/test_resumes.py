"""Tests for master resume CRUD endpoints."""
import pytest
import uuid
from fastapi.testclient import TestClient


def test_create_resume(client: TestClient, auth_headers):
    response = client.post("/api/v1/resumes/", headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["completeness"] == 0.0
    assert data["version"] == 1


def test_list_resumes_empty(client: TestClient, auth_headers):
    response = client.get("/api/v1/resumes/", headers=auth_headers)
    assert response.status_code == 200
    assert response.json() == []


def test_list_resumes_after_create(client: TestClient, auth_headers):
    client.post("/api/v1/resumes/", headers=auth_headers)
    client.post("/api/v1/resumes/", headers=auth_headers)

    response = client.get("/api/v1/resumes/", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_resume_detail(client: TestClient, auth_headers):
    create_resp = client.post("/api/v1/resumes/", headers=auth_headers)
    resume_id = create_resp.json()["id"]

    response = client.get(f"/api/v1/resumes/{resume_id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == resume_id
    assert data["sections"] == []
    assert data["experiences"] == []
    assert data["education_entries"] == []


def test_get_resume_not_found(client: TestClient, auth_headers):
    fake_id = str(uuid.uuid4())
    response = client.get(f"/api/v1/resumes/{fake_id}", headers=auth_headers)
    assert response.status_code == 404


def test_delete_resume(client: TestClient, auth_headers):
    create_resp = client.post("/api/v1/resumes/", headers=auth_headers)
    resume_id = create_resp.json()["id"]

    delete_resp = client.delete(f"/api/v1/resumes/{resume_id}", headers=auth_headers)
    assert delete_resp.status_code == 204

    get_resp = client.get(f"/api/v1/resumes/{resume_id}", headers=auth_headers)
    assert get_resp.status_code == 404


def test_update_resume_version(client: TestClient, auth_headers):
    create_resp = client.post("/api/v1/resumes/", headers=auth_headers)
    resume_id = create_resp.json()["id"]

    resp = client.put(f"/api/v1/resumes/{resume_id}", headers=auth_headers, json={"version": 3})
    assert resp.status_code == 200
    assert resp.json()["version"] == 3


def test_update_resume_not_found(client: TestClient, auth_headers):
    fake_id = str(uuid.uuid4())
    resp = client.put(f"/api/v1/resumes/{fake_id}", headers=auth_headers, json={"version": 2})
    assert resp.status_code == 404


def test_cannot_access_another_users_resume(client: TestClient, auth_headers, session):
    from app.models.resume import MasterResume as MR
    other_resume = MR(user_id=uuid.uuid4())
    session.add(other_resume)
    session.commit()
    session.refresh(other_resume)

    resp = client.get(f"/api/v1/resumes/{other_resume.id}", headers=auth_headers)
    assert resp.status_code == 403


def test_cannot_delete_another_users_resume(client: TestClient, auth_headers, session):
    from app.models.resume import MasterResume as MR
    other_resume = MR(user_id=uuid.uuid4())
    session.add(other_resume)
    session.commit()
    session.refresh(other_resume)

    resp = client.delete(f"/api/v1/resumes/{other_resume.id}", headers=auth_headers)
    assert resp.status_code == 403


def test_completeness_increases_with_sections(client: TestClient, auth_headers):
    """Adding a skills section should increase completeness above 0."""
    create_resp = client.post("/api/v1/resumes/", headers=auth_headers)
    resume_id = create_resp.json()["id"]

    client.post(
        f"/api/v1/resumes/{resume_id}/sections/",
        headers=auth_headers,
        json={
            "section_type": "skills",
            "content": {
                "programming_languages": [
                    {"name": "Python", "proficiency": "expert", "years": 5}
                ],
                "frameworks": ["FastAPI", "Django"],
            },
        },
    )

    resume_resp = client.get(f"/api/v1/resumes/{resume_id}", headers=auth_headers)
    assert resume_resp.json()["completeness"] > 0.0
