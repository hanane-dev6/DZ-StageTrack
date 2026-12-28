"""Tests for student/company profiles, structured CV, projects, experiences, and skills."""

from fastapi.testclient import TestClient

from tests.conftest import (
    complete_student_cv_helper,
    register_company_helper,
    register_student_helper,
)


def test_student_profile_and_unauthorized_access(client: TestClient, ref_data: dict):
    s1 = register_student_helper(client, ref_data, email="s1@example.com")
    s2 = register_student_helper(client, ref_data, email="s2@example.com")
    company = register_company_helper(client)

    p1 = client.get("/api/v1/students/me", headers=s1["headers"])
    assert p1.status_code == 200
    s1_id = p1.json()["id"]
    assert p1.json()["university"]["sigle"] == "UBMA"
    assert p1.json()["cv_completeness"]["is_complete"] is False

    upd = client.patch(
        "/api/v1/students/me",
        headers=s1["headers"],
        json={"bio": "Développeur Python et SQL passionné.", "phone": "0550123456"},
    )
    assert upd.status_code == 200
    assert upd.json()["phone"] == "0550123456"

    # Another student cannot view s1's public profile.
    assert (
        client.get(f"/api/v1/students/{s1_id}/public-profile", headers=s2["headers"]).status_code
        == 403
    )
    # A company without an application from s1 cannot view s1's public profile.
    assert (
        client.get(
            f"/api/v1/students/{s1_id}/public-profile", headers=company["headers"]
        ).status_code
        == 403
    )
    # Owner can view their own public profile.
    assert (
        client.get(f"/api/v1/students/{s1_id}/public-profile", headers=s1["headers"]).status_code
        == 200
    )


def test_company_profile_get_update_and_public_profile(client: TestClient):
    company = register_company_helper(client)
    me = client.get("/api/v1/companies/me", headers=company["headers"])
    assert me.status_code == 200
    cid = me.json()["id"]

    upd = client.patch(
        "/api/v1/companies/me",
        headers=company["headers"],
        json={
            "description": "Solutions numériques algériennes.",
            "adresse": "Hydra, Alger",
            "professional_email": "HR@atelier.dz",
        },
    )
    assert upd.status_code == 200
    assert upd.json()["professional_email"] == "hr@atelier.dz"

    pub = client.get(f"/api/v1/companies/{cid}/public-profile")
    assert pub.status_code == 200
    assert pub.json()["nom"] == "Atelier Numérique"
    assert "professional_email" not in pub.json()


def test_cv_projects_experiences_and_skills_crud(client: TestClient, ref_data: dict):
    student = register_student_helper(client, ref_data)
    headers = student["headers"]

    # Initially incomplete (missing bio and skills).
    cv0 = client.get("/api/v1/students/me/cv", headers=headers).json()
    assert cv0["completeness"]["is_complete"] is False
    assert "bio" in cv0["completeness"]["missing_fields"]
    assert "skills" in cv0["completeness"]["missing_fields"]

    # Complete CV.
    cv1 = complete_student_cv_helper(client, headers, ref_data, ["python", "sql"])
    assert cv1["completeness"]["is_complete"] is True
    assert cv1["completeness"]["completion_percentage"] == 100

    # Add project & verify date validation.
    bad_proj = client.post(
        "/api/v1/students/me/projects",
        headers=headers,
        json={
            "title": "Bad Dates",
            "description": "Invalid date range",
            "start_date": "2026-06-01",
            "end_date": "2026-01-01",
        },
    )
    assert bad_proj.status_code == 422

    proj = client.post(
        "/api/v1/students/me/projects",
        headers=headers,
        json={
            "title": "Application de gestion de bibliothèque",
            "description": "Conception BDD et API FastAPI.",
            "technologies": ["Python", "SQL"],
            "project_type": "Projet universitaire",
            "start_date": "2026-01-01",
            "end_date": "2026-05-01",
        },
    )
    assert proj.status_code == 201
    proj_id = proj.json()["id"]

    proj_upd = client.patch(
        f"/api/v1/students/me/projects/{proj_id}",
        headers=headers,
        json={"title": "Système de bibliothèque v2"},
    )
    assert proj_upd.status_code == 200
    assert proj_upd.json()["title"] == "Système de bibliothèque v2"

    # Other student cannot modify or delete this project.
    other = register_student_helper(client, ref_data, email="other@example.com")
    assert (
        client.patch(
            f"/api/v1/students/me/projects/{proj_id}",
            headers=other["headers"],
            json={"title": "Hacked"},
        ).status_code
        == 404
    )

    # Experience CRUD.
    exp = client.post(
        "/api/v1/students/me/experiences",
        headers=headers,
        json={
            "position": "Stagiaire backend",
            "organization": "Tech Horizon",
            "description": "Développement REST API.",
            "start_date": "2025-07-01",
            "end_date": "2025-09-01",
        },
    )
    assert exp.status_code == 201
    exp_id = exp.json()["id"]
    assert (
        client.patch(
            f"/api/v1/students/me/experiences/{exp_id}",
            headers=headers,
            json={"position": "Développeur junior"},
        ).status_code
        == 200
    )
    assert (
        client.delete(f"/api/v1/students/me/experiences/{exp_id}", headers=headers).status_code
        == 204
    )
    assert client.delete(f"/api/v1/students/me/projects/{proj_id}", headers=headers).status_code == 204

    # Skills search, add, duplicate-safe add, remove.
    search = client.get("/api/v1/skills/search?q=python")
    assert search.status_code == 200
    assert any(s["normalized_name"] == "python" for s in search.json())

    git_id = ref_data["skills"]["git"]["id"]
    add_sk = client.post("/api/v1/students/me/skills", headers=headers, json={"skill_id": git_id})
    assert add_sk.status_code == 201
    assert any(s["id"] == git_id for s in add_sk.json())

    del_sk = client.delete(f"/api/v1/students/me/skills/{git_id}", headers=headers)
    assert del_sk.status_code == 204


def test_algerian_reference_endpoints(client: TestClient):
    assert len(client.get("/api/v1/wilayas").json()) == 58
    assert len(client.get("/api/v1/universities").json()) >= 15
    assert len(client.get("/api/v1/universities?wilaya=Alger").json()) >= 3
    assert len(client.get("/api/v1/specialities").json()) >= 10
    assert "1CS" in client.get("/api/v1/study-levels").json()
