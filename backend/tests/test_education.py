"""Tests for education CRUD endpoints."""
import uuid
import pytest
from fastapi.testclient import TestClient


BASE = "/api/v1"

SAMPLE_EDU = {
    "institution": "MIT",
    "degree": "BS",
    "field_of_study": "Computer Science",
    "start_date": "2014-09-01",
    "end_date": "2018-05-31",
    "gpa": 3.8,
    "content": {
        "achievements": "Dean's List (2015-2018). GPA: 3.8.",
        "relevant_coursework": "Distributed Systems, Algorithms, Database Systems.",
    },
}


@pytest.fixture
def resume_id(client, auth_headers):
    resp = client.post(f"{BASE}/resumes/", headers=auth_headers, json={"title": "Edu Test"})
    assert resp.status_code == 201
    return resp.json()["id"]


def test_create_education(client, auth_headers, resume_id):
    resp = client.post(
        f"{BASE}/resumes/{resume_id}/education/",
        headers=auth_headers,
        json=SAMPLE_EDU,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["institution"] == "MIT"
    assert data["degree"] == "BS"
    assert data["field_of_study"] == "Computer Science"
    assert data["gpa"] == 3.8


def test_list_education(client, auth_headers, resume_id):
    client.post(f"{BASE}/resumes/{resume_id}/education/", headers=auth_headers, json=SAMPLE_EDU)
    resp = client.get(f"{BASE}/resumes/{resume_id}/education/", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 1


def test_get_education_entry(client, auth_headers, resume_id):
    create_resp = client.post(
        f"{BASE}/resumes/{resume_id}/education/", headers=auth_headers, json=SAMPLE_EDU
    )
    edu_id = create_resp.json()["id"]

    resp = client.get(f"{BASE}/resumes/{resume_id}/education/{edu_id}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["id"] == edu_id


def test_update_education(client, auth_headers, resume_id):
    create_resp = client.post(
        f"{BASE}/resumes/{resume_id}/education/", headers=auth_headers, json=SAMPLE_EDU
    )
    edu_id = create_resp.json()["id"]

    resp = client.put(
        f"{BASE}/resumes/{resume_id}/education/{edu_id}",
        headers=auth_headers,
        json={"gpa": 3.9, "institution": "Harvard"},
    )
    assert resp.status_code == 200
    assert resp.json()["gpa"] == 3.9
    assert resp.json()["institution"] == "Harvard"


def test_delete_education(client, auth_headers, resume_id):
    create_resp = client.post(
        f"{BASE}/resumes/{resume_id}/education/", headers=auth_headers, json=SAMPLE_EDU
    )
    edu_id = create_resp.json()["id"]

    del_resp = client.delete(
        f"{BASE}/resumes/{resume_id}/education/{edu_id}", headers=auth_headers
    )
    assert del_resp.status_code == 204

    # Verify it's gone
    resp = client.get(
        f"{BASE}/resumes/{resume_id}/education/{edu_id}", headers=auth_headers
    )
    assert resp.status_code == 404


def test_education_invalid_dates(client, auth_headers, resume_id):
    """end_date before start_date should fail validation."""
    bad_edu = {**SAMPLE_EDU, "start_date": "2018-01-01", "end_date": "2014-01-01"}
    resp = client.post(
        f"{BASE}/resumes/{resume_id}/education/",
        headers=auth_headers,
        json=bad_edu,
    )
    assert resp.status_code == 422


def test_education_not_found(client, auth_headers, resume_id):
    resp = client.get(
        f"{BASE}/resumes/{resume_id}/education/{uuid.uuid4()}", headers=auth_headers
    )
    assert resp.status_code == 404
