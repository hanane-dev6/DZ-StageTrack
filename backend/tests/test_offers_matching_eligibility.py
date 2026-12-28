"""Tests for offers CRUD, ownership, matching engine, and university eligibility (uml6.svg)."""

from fastapi.testclient import TestClient

from app.models.skill import Skill
from app.services.matching_service import compute_skill_matching
from tests.conftest import (
    complete_student_cv_helper,
    create_offer_helper,
    register_company_helper,
    register_student_helper,
)


def test_matching_engine_unit_cases():
    def sk(name: str, norm: str) -> Skill:
        return Skill(nom=name, normalized_name=norm)

    # 75% matching (3 / 4)
    res_75 = compute_skill_matching(
        [sk("Python", "python"), sk("SQL", "sql"), sk("Git", "git")],
        [sk("Python", "python"), sk("SQL", "sql"), sk("Git", "git"), sk("React", "react")],
    )
    assert res_75.score == 75.0
    assert res_75.total_required == 4
    assert res_75.total_matched == 3
    assert res_75.common_skills == ["Python", "SQL", "Git"]
    assert res_75.missing_skills == ["React"]

    # 100% matching with case/whitespace normalization & duplicate removal
    res_100 = compute_skill_matching(
        [sk("  PYTHON ", ""), sk("sql", "sql")],
        [sk("Python", "python"), sk("PYTHON", "python"), sk("SQL", "sql")],
    )
    assert res_100.score == 100.0
    assert res_100.total_required == 2
    assert res_100.total_matched == 2

    # 0% matching
    res_0 = compute_skill_matching([sk("Java", "java")], [sk("Python", "python")])
    assert res_0.score == 0.0
    assert res_0.missing_skills == ["Python"]

    # Empty required skills (no division by zero)
    res_empty = compute_skill_matching([sk("Python", "python")], [])
    assert res_empty.score == 0.0
    assert res_empty.total_required == 0


def test_offer_crud_and_ownership(client: TestClient, ref_data: dict):
    c1 = register_company_helper(client, email="c1@example.com", nom="Company One")
    c2 = register_company_helper(client, email="c2@example.com", nom="Company Two")

    offer = create_offer_helper(client, c1["headers"], ref_data, titre="Stage Backend FastAPI")
    oid = offer["id"]
    assert offer["statut"] == "PUBLISHED"

    # c2 cannot edit, close, or delete c1's offer.
    assert (
        client.patch(f"/api/v1/offers/{oid}", headers=c2["headers"], json={"titre": "Hijack"}).status_code
        == 403
    )
    assert client.patch(f"/api/v1/offers/{oid}/close", headers=c2["headers"]).status_code == 403
    assert client.delete(f"/api/v1/offers/{oid}", headers=c2["headers"]).status_code == 403

    # c1 can update & close.
    upd = client.patch(
        f"/api/v1/offers/{oid}", headers=c1["headers"], json={"duree": "4 mois"}
    )
    assert upd.status_code == 200
    assert upd.json()["duree"] == "4 mois"

    closed = client.patch(f"/api/v1/offers/{oid}/close", headers=c1["headers"])
    assert closed.status_code == 200
    assert closed.json()["statut"] == "CLOSED"

    # Closed offer is excluded from public listings.
    pub = client.get("/api/v1/offers").json()
    assert pub["total"] == 0

    # c1 still sees it in /companies/me/offers.
    mine = client.get("/api/v1/companies/me/offers", headers=c1["headers"]).json()
    assert mine["total"] == 1


def test_offer_search_filtering_and_eligibility(client: TestClient, ref_data: dict):
    company = register_company_helper(client)
    # Open offer (Annaba, Data Science, Python + SQL -> 100% for Amine)
    o_open = create_offer_helper(
        client,
        company["headers"],
        ref_data,
        titre="Stage Data Science",
        required_skills=["python", "sql"],
        wilaya="Annaba",
    )
    # Open offer (Alger, Web, Python + SQL + Git + React -> 75% for Amine)
    create_offer_helper(
        client,
        company["headers"],
        ref_data,
        titre="Stage développement web",
        required_skills=["python", "sql", "git", "react"],
        wilaya="Alger",
    )
    # Restricted offer (ESI Alger only, Python + SQL + Git -> 100% matching BUT ineligible for UBMA)
    o_restricted = create_offer_helper(
        client,
        company["headers"],
        ref_data,
        titre="Stage logiciel réservé ESI",
        required_skills=["python", "sql", "git"],
        university_sigles=["ESI Alger"],
        wilaya="Alger",
        type_stage="PFE",
    )

    student = register_student_helper(client, ref_data, university_sigle="UBMA")
    complete_student_cv_helper(client, student["headers"], ref_data, ["python", "sql", "git"])

    # Full list for UBMA student shows 3 offers, 2 eligible.
    all_offers = client.get("/api/v1/offers?sort_by=eligible_first", headers=student["headers"]).json()
    assert all_offers["total"] == 3
    assert all_offers["eligible_count"] == 2
    assert all_offers["items"][0]["matching"]["score"] == 100.0
    assert all_offers["items"][0]["eligibility"]["eligible"] is True
    assert all_offers["items"][2]["eligibility"]["eligible"] is False
    assert all_offers["items"][2]["matching"]["score"] == 100.0  # Independent from eligibility!

    # Filter by wilaya, query, type, eligible_only.
    by_wilaya = client.get("/api/v1/offers?wilaya=Annaba", headers=student["headers"]).json()
    assert by_wilaya["total"] == 1
    assert by_wilaya["items"][0]["id"] == o_open["id"]

    by_type = client.get("/api/v1/offers?type_stage=PFE", headers=student["headers"]).json()
    assert by_type["total"] == 1

    only_elig = client.get("/api/v1/offers?eligible_only=true", headers=student["headers"]).json()
    assert only_elig["total"] == 2

    # Dedicated eligibility endpoint.
    el_ok = client.get(f"/api/v1/offers/{o_open['id']}/eligibility", headers=student["headers"])
    assert el_ok.status_code == 200
    assert el_ok.json()["eligible"] is True

    el_no = client.get(
        f"/api/v1/offers/{o_restricted['id']}/eligibility", headers=student["headers"]
    )
    assert el_no.status_code == 200
    assert el_no.json()["eligible"] is False

    # Student from ESI Alger IS eligible.
    esi_student = register_student_helper(
        client, ref_data, email="sarah@esi.dz", university_sigle="ESI Alger"
    )
    el_esi = client.get(
        f"/api/v1/offers/{o_restricted['id']}/eligibility", headers=esi_student["headers"]
    )
    assert el_esi.status_code == 200
    assert el_esi.json()["eligible"] is True
    assert el_esi.json()["reason"] == "University is authorized"
