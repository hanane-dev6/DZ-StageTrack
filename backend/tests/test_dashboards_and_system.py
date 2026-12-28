"""Tests for database-backed dashboards, health, OpenAPI docs, and Alembic migrations."""

from pathlib import Path
import subprocess
import sys

from fastapi.testclient import TestClient

from tests.conftest import (
    complete_student_cv_helper,
    create_offer_helper,
    register_company_helper,
    register_student_helper,
)


def test_student_and_company_dashboards_real_data(client: TestClient, ref_data: dict):
    company = register_company_helper(client)
    o1 = create_offer_helper(
        client, company["headers"], ref_data, titre="Data Science", required_skills=["python", "sql"]
    )
    o2 = create_offer_helper(
        client,
        company["headers"],
        ref_data,
        titre="Dev Web",
        required_skills=["python", "sql", "git", "react"],
    )
    create_offer_helper(client, company["headers"], ref_data, titre="Closed QA", statut="CLOSED")

    student = register_student_helper(client, ref_data)
    complete_student_cv_helper(client, student["headers"], ref_data, ["python", "sql", "git"])

    # Submit two applications and advance one to EN_ETUDE, one to ENTRETIEN.
    a1 = client.post(f"/api/v1/offers/{o1['id']}/apply", headers=student["headers"]).json()["id"]
    a2 = client.post(f"/api/v1/offers/{o2['id']}/apply", headers=student["headers"]).json()["id"]
    client.patch(
        f"/api/v1/companies/me/applications/{a1}/status",
        headers=company["headers"],
        json={"statut": "EN_ETUDE"},
    )
    client.patch(
        f"/api/v1/companies/me/applications/{a2}/status",
        headers=company["headers"],
        json={"statut": "EN_ETUDE"},
    )
    client.patch(
        f"/api/v1/companies/me/applications/{a2}/status",
        headers=company["headers"],
        json={"statut": "ENTRETIEN"},
    )

    s_dash = client.get("/api/v1/students/me/dashboard", headers=student["headers"])
    assert s_dash.status_code == 200
    s_data = s_dash.json()
    assert s_data["stats"]["total_applications"] == 2
    assert s_data["stats"]["under_review_count"] == 1
    assert s_data["stats"]["interview_count"] == 1
    assert s_data["cv_completeness"]["is_complete"] is True
    assert len(s_data["recommended_offers"]) == 2
    assert len(s_data["recent_applications"]) == 2

    c_dash = client.get("/api/v1/companies/me/dashboard", headers=company["headers"])
    assert c_dash.status_code == 200
    c_data = c_dash.json()
    assert c_data["stats"]["active_offers"] == 2
    assert c_data["stats"]["closed_offers"] == 1
    assert c_data["stats"]["total_applications"] == 2
    assert c_data["stats"]["under_review_applications"] == 1
    assert c_data["stats"]["interview_applications"] == 1
    assert len(c_data["offer_statistics"]) == 3
    assert len(c_data["recent_applications"]) == 2


def test_docs_redoc_and_health_endpoints(client: TestClient):
    assert client.get("/").status_code == 200
    assert client.get("/docs").status_code == 200
    assert client.get("/redoc").status_code == 200
    openapi = client.get("/openapi.json")
    assert openapi.status_code == 200
    assert openapi.json()["info"]["title"] == "DZ-StageTrack API"

    # Note: /health checks the configured module engine (may be offline if local Postgres creds aren't set).
    health = client.get("/health")
    assert health.status_code in (200, 503)
    assert "status" in health.json()


def test_alembic_upgrade_downgrade_cycle(tmp_path: Path):
    backend_dir = Path(__file__).resolve().parent.parent
    db_file = tmp_path / "alembic_smoke.db"
    env = {"DATABASE_URL": f"sqlite:///{db_file.as_posix()}"}

    import os

    full_env = {**os.environ, **env}
    up1 = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=str(backend_dir),
        env=full_env,
        capture_output=True,
        text=True,
    )
    assert up1.returncode == 0, up1.stderr

    down = subprocess.run(
        [sys.executable, "-m", "alembic", "downgrade", "base"],
        cwd=str(backend_dir),
        env=full_env,
        capture_output=True,
        text=True,
    )
    assert down.returncode == 0, down.stderr

    up2 = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=str(backend_dir),
        env=full_env,
        capture_output=True,
        text=True,
    )
    assert up2.returncode == 0, up2.stderr
