"""Authentication, JWT, and RBAC tests."""

from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient
import jwt

from app.core.config import get_settings
from tests.conftest import register_company_helper, register_student_helper


def test_student_registration_success_and_password_hidden(client: TestClient, ref_data: dict):
    data = register_student_helper(client, ref_data)
    assert data["token_type"] == "bearer"
    assert data["user"]["role"] == "STUDENT"
    assert data["user"]["email"] == "amine@example.com"
    assert "password_hash" not in data["user"]
    assert "password" not in data["user"]

    me = client.get("/api/v1/auth/me", headers=data["headers"])
    assert me.status_code == 200
    assert me.json()["display_name"] == "Amine Ahmed"
    assert me.json()["initials"] == "AA"


def test_company_registration_success(client: TestClient):
    data = register_company_helper(client)
    assert data["user"]["role"] == "COMPANY"
    me = client.get("/api/v1/auth/me", headers=data["headers"])
    assert me.status_code == 200
    assert me.json()["display_name"] == "Atelier Numérique"
    assert me.json()["initials"] == "AN"


def test_duplicate_email_rejected(client: TestClient, ref_data: dict):
    register_student_helper(client, ref_data, email="dup@example.com")
    resp = client.post(
        "/api/v1/auth/register/student",
        json={
            "email": "DUP@example.com",
            "password": "StrongPass123!",
            "prenom": "Other",
            "nom": "User",
        },
    )
    assert resp.status_code == 409
    assert resp.json()["code"] == "EMAIL_EXISTS"


def test_password_mismatch_and_weak_password(client: TestClient):
    r1 = client.post(
        "/api/v1/auth/register/student",
        json={
            "email": "a@example.com",
            "password": "StrongPass123!",
            "password_confirm": "Different123!",
            "prenom": "A",
            "nom": "B",
        },
    )
    assert r1.status_code == 422

    r2 = client.post(
        "/api/v1/auth/register/student",
        json={"email": "b@example.com", "password": "123", "prenom": "A", "nom": "B"},
    )
    assert r2.status_code == 422


def test_login_valid_and_invalid_credentials(client: TestClient, ref_data: dict):
    register_student_helper(client, ref_data, email="login@example.com", password="MyPassword99")

    ok = client.post(
        "/api/v1/auth/login",
        json={"email": "LOGIN@example.com", "password": "MyPassword99"},
    )
    assert ok.status_code == 200
    assert ok.json()["access_token"]

    bad = client.post(
        "/api/v1/auth/login",
        json={"email": "login@example.com", "password": "WrongPassword"},
    )
    assert bad.status_code == 401
    assert bad.json()["code"] == "INVALID_CREDENTIALS"


def test_refresh_token_and_wrong_token_type(client: TestClient, ref_data: dict):
    data = register_student_helper(client, ref_data)
    refreshed = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": data["refresh_token"]},
    )
    assert refreshed.status_code == 200
    assert refreshed.json()["access_token"]

    # Using access token on refresh endpoint must fail.
    wrong = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": data["access_token"]},
    )
    assert wrong.status_code == 401

    # Using refresh token as Bearer access token must fail.
    bad_me = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {data['refresh_token']}"},
    )
    assert bad_me.status_code == 401


def test_expired_and_invalid_jwt_rejected(client: TestClient):
    settings = get_settings()
    now = datetime.now(UTC)
    expired = jwt.encode(
        {
            "sub": "1",
            "role": "STUDENT",
            "typ": "access",
            "iat": int((now - timedelta(hours=2)).timestamp()),
            "exp": int((now - timedelta(hours=1)).timestamp()),
        },
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )
    r_exp = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {expired}"})
    assert r_exp.status_code == 401
    assert r_exp.json()["code"] == "TOKEN_EXPIRED"

    r_bad = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer not-a-real-jwt"})
    assert r_bad.status_code == 401
    assert r_bad.json()["code"] == "INVALID_TOKEN"

    r_missing = client.get("/api/v1/auth/me")
    assert r_missing.status_code == 401


def test_role_based_access_control(client: TestClient, ref_data: dict):
    student = register_student_helper(client, ref_data)
    company = register_company_helper(client)

    # Student cannot hit company-only endpoints.
    assert client.get("/api/v1/companies/me", headers=student["headers"]).status_code == 403
    assert client.get("/api/v1/companies/me/offers", headers=student["headers"]).status_code == 403

    # Company cannot hit student-only endpoints.
    assert client.get("/api/v1/students/me", headers=company["headers"]).status_code == 403
    assert client.get("/api/v1/students/me/cv", headers=company["headers"]).status_code == 403
    assert client.get("/api/v1/github/status", headers=company["headers"]).status_code == 403
