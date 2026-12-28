"""Shared Pytest fixtures using an isolated in-memory database per test."""

from collections.abc import Generator
from datetime import date, timedelta
import os

# Disable rate limiting defaults cleanly unless explicitly enabled by a test.
os.environ.setdefault("ENVIRONMENT", "test")
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-at-least-32-characters-long-123456")
os.environ.setdefault("RATE_LIMIT_ENABLED", "false")

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.core.rate_limit import rate_limiter
from app.db.seed import seed_reference_data
from app.main import app


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, expire_on_commit=False)
    session = TestingSessionLocal()
    seed_reference_data(session)

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    rate_limiter.reset()

    def _override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def ref_data(client: TestClient) -> dict:
    """Return seeded universities, specialities, and skills lookup maps."""
    unis = client.get("/api/v1/universities").json()
    specs = client.get("/api/v1/specialities").json()
    skills = client.get("/api/v1/skills").json()
    return {
        "universities": {u["sigle"] or u["nom"]: u for u in unis},
        "specialities": {s["nom"]: s for s in specs},
        "skills": {s["normalized_name"]: s for s in skills},
    }


def register_student_helper(
    client: TestClient,
    ref_data: dict,
    *,
    email: str = "amine@example.com",
    password: str = "StrongPass123!",
    prenom: str = "Amine",
    nom: str = "Ahmed",
    university_sigle: str | None = "UBMA",
    speciality_name: str | None = "Informatique",
    study_level: str | None = "1CS",
    wilaya: str | None = "Annaba",
) -> dict:
    payload = {
        "email": email,
        "password": password,
        "password_confirm": password,
        "prenom": prenom,
        "nom": nom,
        "university_id": ref_data["universities"][university_sigle]["id"] if university_sigle else None,
        "speciality_id": ref_data["specialities"][speciality_name]["id"] if speciality_name else None,
        "study_level": study_level,
        "wilaya": wilaya,
    }
    resp = client.post("/api/v1/auth/register/student", json=payload)
    assert resp.status_code == 201, resp.text
    data = resp.json()
    data["headers"] = {"Authorization": f"Bearer {data['access_token']}"}
    return data


def register_company_helper(
    client: TestClient,
    *,
    email: str = "contact@atelier.dz",
    password: str = "StrongPass123!",
    nom: str = "Atelier Numérique",
    wilaya: str = "Alger",
    secteur_activite: str = "Informatique",
) -> dict:
    payload = {
        "email": email,
        "password": password,
        "password_confirm": password,
        "nom": nom,
        "recruiter_first_name": "Sara",
        "recruiter_last_name": "Benali",
        "wilaya": wilaya,
        "secteur_activite": secteur_activite,
    }
    resp = client.post("/api/v1/auth/register/company", json=payload)
    assert resp.status_code == 201, resp.text
    data = resp.json()
    data["headers"] = {"Authorization": f"Bearer {data['access_token']}"}
    return data


def complete_student_cv_helper(
    client: TestClient,
    headers: dict,
    ref_data: dict,
    skill_names: list[str] | None = None,
    bio: str = "Étudiant passionné par le développement backend et l'analyse de données.",
) -> dict:
    skills = skill_names if skill_names is not None else ["python", "sql", "git"]
    skill_ids = [ref_data["skills"][name.lower()]["id"] for name in skills]
    resp = client.put(
        "/api/v1/students/me/cv",
        headers=headers,
        json={"bio": bio, "skill_ids": skill_ids},
    )
    assert resp.status_code == 200, resp.text
    return resp.json()


def create_offer_helper(
    client: TestClient,
    headers: dict,
    ref_data: dict,
    *,
    titre: str = "Stage en développement web",
    required_skills: list[str] | None = None,
    university_sigles: list[str] | None = None,
    wilaya: str = "Alger",
    duree: str = "3 mois",
    date_limite: date | None = None,
    type_stage: str = "STAGE",
    statut: str = "PUBLISHED",
) -> dict:
    req_skills = required_skills if required_skills is not None else ["python", "sql", "git", "react"]
    skill_ids = [ref_data["skills"][s.lower()]["id"] for s in req_skills]
    uni_ids = (
        [ref_data["universities"][sig]["id"] for sig in university_sigles]
        if university_sigles
        else []
    )
    deadline = date_limite or (date.today() + timedelta(days=30))
    resp = client.post(
        "/api/v1/offers",
        headers=headers,
        json={
            "titre": titre,
            "description": "Participer à la création d'une application web complète.",
            "missions": "Développer, tester et documenter les APIs.",
            "lieu": f"{wilaya}, Algérie",
            "wilaya": wilaya,
            "duree": duree,
            "date_limite": deadline.isoformat(),
            "type_stage": type_stage,
            "statut": statut,
            "required_skill_ids": skill_ids,
            "authorized_university_ids": uni_ids,
        },
    )
    assert resp.status_code == 201, resp.text
    return resp.json()
