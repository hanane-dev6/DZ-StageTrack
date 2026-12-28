"""Database-backed dashboard aggregation services for students and companies."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.company import Company
from app.models.offer import Offer
from app.models.student import Student
from app.schemas.company import (
    CompanyDashboardOut,
    CompanyDashboardStatsOut,
    CompanyOfferStatOut,
)
from app.schemas.reference import SkillOut
from app.schemas.student import StudentDashboardOut, StudentDashboardStatsOut
from app.services.application_service import list_company_applications, list_student_applications
from app.services.cv_service import evaluate_cv_completeness
from app.services.offer_service import list_public_offers
from app.utils.enums import ApplicationStatus, OfferStatus


def get_student_dashboard(db: Session, student: Student) -> StudentDashboardOut:
    """Compute real PostgreSQL statistics and recommendations for the student dashboard."""
    rows = db.execute(
        select(Application.statut, func.count(Application.id))
        .where(Application.student_id == student.id)
        .group_by(Application.statut)
    ).all()
    counts = {status: cnt for status, cnt in rows}
    total = sum(counts.values())

    stats = StudentDashboardStatsOut(
        total_applications=total,
        received_count=counts.get(ApplicationStatus.RECUE.value, 0),
        under_review_count=counts.get(ApplicationStatus.EN_ETUDE.value, 0),
        interview_count=counts.get(ApplicationStatus.ENTRETIEN.value, 0),
        accepted_count=counts.get(ApplicationStatus.ACCEPTEE.value, 0),
        rejected_count=counts.get(ApplicationStatus.REFUSEE.value, 0),
    )

    recent_applications = list_student_applications(db, student)[:5]
    recommended = list_public_offers(
        db,
        student=student,
        eligible_only=True,
        sort_by="score_desc",
        page=1,
        page_size=4,
    ).items

    return StudentDashboardOut(
        student_id=student.id,
        prenom=student.prenom,
        nom=student.nom,
        stats=stats,
        cv_completeness=evaluate_cv_completeness(student),
        skills=[SkillOut.model_validate(s) for s in student.skills],
        recommended_offers=recommended,
        recent_applications=recent_applications,
    )


def get_company_dashboard(db: Session, company: Company) -> CompanyDashboardOut:
    """Compute real PostgreSQL statistics for the company dashboard."""
    offer_status_rows = db.execute(
        select(Offer.statut, func.count(Offer.id))
        .where(Offer.company_id == company.id)
        .group_by(Offer.statut)
    ).all()
    offer_counts = {status: cnt for status, cnt in offer_status_rows}

    app_status_rows = db.execute(
        select(Application.statut, func.count(Application.id))
        .join(Offer, Application.offer_id == Offer.id)
        .where(Offer.company_id == company.id)
        .group_by(Application.statut)
    ).all()
    app_counts = {status: cnt for status, cnt in app_status_rows}
    total_apps = sum(app_counts.values())

    stats = CompanyDashboardStatsOut(
        active_offers=offer_counts.get(OfferStatus.PUBLISHED.value, 0),
        draft_offers=offer_counts.get(OfferStatus.DRAFT.value, 0),
        closed_offers=offer_counts.get(OfferStatus.CLOSED.value, 0),
        total_applications=total_apps,
        received_applications=app_counts.get(ApplicationStatus.RECUE.value, 0),
        under_review_applications=app_counts.get(ApplicationStatus.EN_ETUDE.value, 0),
        interview_applications=app_counts.get(ApplicationStatus.ENTRETIEN.value, 0),
        accepted_applications=app_counts.get(ApplicationStatus.ACCEPTEE.value, 0),
        rejected_applications=app_counts.get(ApplicationStatus.REFUSEE.value, 0),
    )

    offers = list(
        db.scalars(
            select(Offer)
            .where(Offer.company_id == company.id)
            .order_by(Offer.created_at.desc())
        ).all()
    )
    offer_ids = [o.id for o in offers]
    per_offer_counts: dict[int, int] = {}
    if offer_ids:
        rows = db.execute(
            select(Application.offer_id, func.count(Application.id))
            .where(Application.offer_id.in_(offer_ids))
            .group_by(Application.offer_id)
        ).all()
        per_offer_counts = {oid: cnt for oid, cnt in rows}

    offer_statistics = [
        CompanyOfferStatOut(
            id=o.id,
            titre=o.titre,
            wilaya=o.wilaya,
            duree=o.duree,
            statut=OfferStatus(o.statut),
            date_limite=o.date_limite,
            applications_count=per_offer_counts.get(o.id, 0),
        )
        for o in offers
    ]

    recent_applications = list_company_applications(db, company, sort_by="recent")[:5]

    return CompanyDashboardOut(
        company_id=company.id,
        nom=company.nom,
        stats=stats,
        offer_statistics=offer_statistics,
        recent_applications=recent_applications,
    )
