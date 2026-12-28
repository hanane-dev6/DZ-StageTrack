"""Tests for application lifecycle, validation rules, and strict uml3.svg state transitions."""

from datetime import date, timedelta

from fastapi.testclient import TestClient

from tests.conftest import (
    complete_student_cv_helper,
    create_offer_helper,
    register_company_helper,
    register_student_helper,
)


def test_application_business_rules_and_guards(client: TestClient, ref_data: dict):
    company = register_company_helper(client)
    other_company = register_company_helper(client, email="other@corp.dz", nom="Other Corp")

    o_open = create_offer_helper(
        client, company["headers"], ref_data, required_skills=["python", "sql", "git", "react"]
    )
    o_closed = create_offer_helper(client, company["headers"], ref_data, statut="CLOSED")
    o_draft = create_offer_helper(client, company["headers"], ref_data, statut="DRAFT")
    o_expired = create_offer_helper(
        client,
        company["headers"],
        ref_data,
        date_limite=date.today() - timedelta(days=1),
    )
    o_restricted = create_offer_helper(
        client, company["headers"], ref_data, university_sigles=["ESI Alger"]
    )

    student = register_student_helper(client, ref_data, university_sigle="UBMA")

    # Incomplete CV blocked with 422 listing missing fields.
    r_inc = client.post(f"/api/v1/offers/{o_open['id']}/apply", headers=student["headers"])
    assert r_inc.status_code == 422
    assert r_inc.json()["code"] == "CV_INCOMPLETE"
    assert "bio" in r_inc.json()["meta"]["missing_fields"]
    assert "skills" in r_inc.json()["meta"]["missing_fields"]

    # Complete CV.
    complete_student_cv_helper(client, student["headers"], ref_data, ["python", "sql", "git"])

    # Closed, draft, expired offers blocked with 409.
    assert (
        client.post(f"/api/v1/offers/{o_closed['id']}/apply", headers=student["headers"]).status_code
        == 409
    )
    assert (
        client.post(f"/api/v1/offers/{o_draft['id']}/apply", headers=student["headers"]).status_code
        == 409
    )
    assert (
        client.post(
            f"/api/v1/offers/{o_expired['id']}/apply", headers=student["headers"]
        ).status_code
        == 409
    )

    # Unauthorized university blocked with 403.
    r_unelig = client.post(
        f"/api/v1/offers/{o_restricted['id']}/apply", headers=student["headers"]
    )
    assert r_unelig.status_code == 403
    assert r_unelig.json()["code"] == "UNIVERSITY_NOT_ELIGIBLE"

    # Valid application succeeds with RECUE and score 75.0.
    ok = client.post(f"/api/v1/offers/{o_open['id']}/apply", headers=student["headers"])
    assert ok.status_code == 201
    app_data = ok.json()
    assert app_data["statut"] == "RECUE"
    assert app_data["status_label"] == "Reçue"
    assert app_data["score_matching"] == 75.0
    assert app_data["allowed_next_statuses"] == ["EN_ETUDE"]
    app_id = app_data["id"]

    # Duplicate application blocked with 409.
    dup = client.post(f"/api/v1/offers/{o_open['id']}/apply", headers=student["headers"])
    assert dup.status_code == 409
    assert dup.json()["code"] == "DUPLICATE_APPLICATION"

    # Company that owns the offer can now view the student's public profile & CV!
    student_id = client.get("/api/v1/students/me", headers=student["headers"]).json()["id"]
    assert (
        client.get(
            f"/api/v1/students/{student_id}/public-profile", headers=company["headers"]
        ).status_code
        == 200
    )
    # Other company CANNOT view the student's profile or application.
    assert (
        client.get(
            f"/api/v1/students/{student_id}/public-profile", headers=other_company["headers"]
        ).status_code
        == 403
    )
    assert (
        client.get(
            f"/api/v1/companies/me/applications/{app_id}", headers=other_company["headers"]
        ).status_code
        == 403
    )
    assert (
        client.patch(
            f"/api/v1/companies/me/applications/{app_id}/status",
            headers=other_company["headers"],
            json={"statut": "EN_ETUDE"},
        ).status_code
        == 403
    )

    # Another student cannot view this student's application.
    s2 = register_student_helper(client, ref_data, email="s2@example.com")
    assert (
        client.get(
            f"/api/v1/students/me/applications/{app_id}", headers=s2["headers"]
        ).status_code
        == 403
    )


def test_uml3_strict_state_transitions_and_audit_history(client: TestClient, ref_data: dict):
    company = register_company_helper(client)
    o1 = create_offer_helper(client, company["headers"], ref_data, titre="Offer Accept")
    o2 = create_offer_helper(client, company["headers"], ref_data, titre="Offer Refuse")

    student = register_student_helper(client, ref_data)
    complete_student_cv_helper(client, student["headers"], ref_data)

    a1_id = client.post(f"/api/v1/offers/{o1['id']}/apply", headers=student["headers"]).json()["id"]
    a2_id = client.post(f"/api/v1/offers/{o2['id']}/apply", headers=student["headers"]).json()["id"]

    # Illegal skip: RECUE -> ENTRETIEN
    skip = client.patch(
        f"/api/v1/companies/me/applications/{a1_id}/status",
        headers=company["headers"],
        json={"statut": "ENTRETIEN"},
    )
    assert skip.status_code == 409
    assert skip.json()["code"] == "INVALID_STATUS_TRANSITION"

    # Valid: RECUE -> EN_ETUDE
    step1 = client.patch(
        f"/api/v1/companies/me/applications/{a1_id}/status",
        headers=company["headers"],
        json={"statut": "EN_ETUDE", "note": "Profil intéressant."},
    )
    assert step1.status_code == 200
    assert step1.json()["statut"] == "EN_ETUDE"
    assert step1.json()["allowed_next_statuses"] == ["ENTRETIEN"]

    # EXPLICIT UML RULE: EN_ETUDE -> REFUSEE MUST BE REJECTED!
    illegal_refuse = client.patch(
        f"/api/v1/companies/me/applications/{a1_id}/status",
        headers=company["headers"],
        json={"statut": "REFUSEE"},
    )
    assert illegal_refuse.status_code == 409
    assert illegal_refuse.json()["code"] == "INVALID_STATUS_TRANSITION"

    # Valid: EN_ETUDE -> ENTRETIEN
    step2 = client.patch(
        f"/api/v1/companies/me/applications/{a1_id}/status",
        headers=company["headers"],
        json={"statut": "ENTRETIEN"},
    )
    assert step2.status_code == 200
    assert sorted(step2.json()["allowed_next_statuses"]) == ["ACCEPTEE", "REFUSEE"]

    # Valid: ENTRETIEN -> ACCEPTEE (terminal)
    step3 = client.patch(
        f"/api/v1/companies/me/applications/{a1_id}/status",
        headers=company["headers"],
        json={"statut": "ACCEPTEE", "note": "Bienvenue !"},
    )
    assert step3.status_code == 200
    assert step3.json()["statut"] == "ACCEPTEE"
    assert step3.json()["allowed_next_statuses"] == []
    assert len(step3.json()["history"]) == 4  # None->RECUE, EN_ETUDE, ENTRETIEN, ACCEPTEE

    # Terminal state locked.
    locked = client.patch(
        f"/api/v1/companies/me/applications/{a1_id}/status",
        headers=company["headers"],
        json={"statut": "REFUSEE"},
    )
    assert locked.status_code == 409
    assert locked.json()["code"] == "TERMINAL_STATE"

    # Second application: RECUE -> EN_ETUDE -> ENTRETIEN -> REFUSEE (terminal)
    client.patch(
        f"/api/v1/companies/me/applications/{a2_id}/status",
        headers=company["headers"],
        json={"statut": "EN_ETUDE"},
    )
    client.patch(
        f"/api/v1/companies/me/applications/{a2_id}/status",
        headers=company["headers"],
        json={"statut": "ENTRETIEN"},
    )
    ref = client.patch(
        f"/api/v1/companies/me/applications/{a2_id}/status",
        headers=company["headers"],
        json={"statut": "REFUSEE"},
    )
    assert ref.status_code == 200
    assert ref.json()["statut"] == "REFUSEE"
    assert ref.json()["allowed_next_statuses"] == []
