"""Application lifecycle service enforcing uml3.svg and uml6.svg rules."""

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import (
    ConflictException,
    ForbiddenException,
    NotFoundException,
    UnprocessableException,
)
from app.models.application import Application, ApplicationStatusHistory
from app.models.company import Company
from app.models.offer import Offer
from app.models.student import Student
from app.schemas.application import (
    ApplicationCompanyDetailOut,
    ApplicationCompanyOut,
    ApplicationHistoryOut,
    ApplicationOfferSummaryOut,
    ApplicationStatusUpdateRequest,
    ApplicationStudentOut,
    ApplicationStudentSummaryOut,
)
from app.schemas.reference import UniversityOut
from app.services.cv_service import build_cv_response, evaluate_cv_completeness
from app.services.eligibility_service import check_university_eligibility
from app.services.matching_service import compute_offer_matching
from app.utils.enums import (
    ALLOWED_APPLICATION_TRANSITIONS,
    APPLICATION_STATUS_LABELS,
    TERMINAL_APPLICATION_STATUSES,
    ApplicationStatus,
    InternshipType,
    OfferStatus,
)


def _offer_summary(offer: Offer) -> ApplicationOfferSummaryOut:
    return ApplicationOfferSummaryOut(
        id=offer.id,
        titre=offer.titre,
        company_id=offer.company_id,
        company_name=offer.company.nom,
        wilaya=offer.wilaya,
        lieu=offer.lieu,
        duree=offer.duree,
        date_limite=offer.date_limite,
        type_stage=InternshipType(offer.type_stage),
        statut=OfferStatus(offer.statut),
    )


def _student_summary(student: Student) -> ApplicationStudentSummaryOut:
    return ApplicationStudentSummaryOut(
        id=student.id,
        nom=student.nom,
        prenom=student.prenom,
        email=student.user.email,
        wilaya=student.wilaya,
        study_level=student.study_level,
        university=UniversityOut.model_validate(student.university) if student.university else None,
        speciality_name=student.speciality.nom if student.speciality else None,
        github_username=student.github_username,
    )


def _load_application_query():
    return select(Application).options(
        selectinload(Application.offer).selectinload(Offer.company),
        selectinload(Application.offer).selectinload(Offer.required_skills),
        selectinload(Application.student).selectinload(Student.user),
        selectinload(Application.student).selectinload(Student.university),
        selectinload(Application.student).selectinload(Student.speciality),
        selectinload(Application.student).selectinload(Student.skills),
        selectinload(Application.student).selectinload(Student.projects),
        selectinload(Application.student).selectinload(Student.experiences),
        selectinload(Application.history),
    )


def build_application_student_out(app_obj: Application) -> ApplicationStudentOut:
    status_enum = ApplicationStatus(app_obj.statut)
    matching = compute_offer_matching(app_obj.student, app_obj.offer)
    return ApplicationStudentOut(
        id=app_obj.id,
        offer_id=app_obj.offer_id,
        offer=_offer_summary(app_obj.offer),
        statut=status_enum,
        status_label=APPLICATION_STATUS_LABELS[status_enum],
        date_candidature=app_obj.date_candidature,
        updated_at=app_obj.updated_at,
        score_matching=app_obj.score_matching,
        matching=matching,
        allowed_next_statuses=list(ALLOWED_APPLICATION_TRANSITIONS[status_enum]),
        history=[ApplicationHistoryOut.model_validate(h) for h in app_obj.history],
    )


def build_application_company_out(app_obj: Application) -> ApplicationCompanyOut:
    status_enum = ApplicationStatus(app_obj.statut)
    return ApplicationCompanyOut(
        id=app_obj.id,
        offer_id=app_obj.offer_id,
        offer_titre=app_obj.offer.titre,
        offer_statut=OfferStatus(app_obj.offer.statut),
        student=_student_summary(app_obj.student),
        statut=status_enum,
        status_label=APPLICATION_STATUS_LABELS[status_enum],
        date_candidature=app_obj.date_candidature,
        updated_at=app_obj.updated_at,
        score_matching=app_obj.score_matching,
        allowed_next_statuses=list(ALLOWED_APPLICATION_TRANSITIONS[status_enum]),
    )


def build_application_company_detail_out(
    db: Session, app_obj: Application
) -> ApplicationCompanyDetailOut:
    status_enum = ApplicationStatus(app_obj.statut)
    matching = compute_offer_matching(app_obj.student, app_obj.offer)
    cv = build_cv_response(db, app_obj.student)
    return ApplicationCompanyDetailOut(
        id=app_obj.id,
        offer_id=app_obj.offer_id,
        offer=_offer_summary(app_obj.offer),
        statut=status_enum,
        status_label=APPLICATION_STATUS_LABELS[status_enum],
        date_candidature=app_obj.date_candidature,
        updated_at=app_obj.updated_at,
        score_matching=app_obj.score_matching,
        matching=matching,
        allowed_next_statuses=list(ALLOWED_APPLICATION_TRANSITIONS[status_enum]),
        cv=cv,
        history=[ApplicationHistoryOut.model_validate(h) for h in app_obj.history],
    )


def apply_to_offer(db: Session, student: Student, offer_id: int) -> ApplicationStudentOut:
    """Submit a student application enforcing all domain & UML rules."""
    offer = db.scalar(
        select(Offer)
        .options(
            selectinload(Offer.company),
            selectinload(Offer.required_skills),
            selectinload(Offer.authorized_universities),
        )
        .where(Offer.id == offer_id)
    )
    if offer is None:
        raise NotFoundException("Offer not found.", code="OFFER_NOT_FOUND")

    if offer.statut != OfferStatus.PUBLISHED.value:
        raise ConflictException(
            "Applications are only accepted for published offers.",
            code="OFFER_NOT_OPEN",
        )

    if offer.date_limite < date.today():
        raise ConflictException(
            "The application deadline for this offer has passed.",
            code="OFFER_DEADLINE_EXPIRED",
        )

    # Independent university eligibility gate (uml6.svg -> HTTP 403).
    eligibility = check_university_eligibility(student, offer)
    if not eligibility.eligible:
        raise ForbiddenException(
            eligibility.reason,
            code="UNIVERSITY_NOT_ELIGIBLE",
        )

    # CV completeness validation.
    completeness = evaluate_cv_completeness(student)
    if not completeness.is_complete:
        raise UnprocessableException(
            completeness.message,
            code="CV_INCOMPLETE",
            extra={"missing_fields": completeness.missing_fields},
        )

    # Prevent duplicate application.
    existing = db.scalar(
        select(Application.id).where(
            Application.student_id == student.id, Application.offer_id == offer.id
        )
    )
    if existing is not None:
        raise ConflictException(
            "You have already applied to this offer.",
            code="DUPLICATE_APPLICATION",
        )

    matching = compute_offer_matching(student, offer)

    application = Application(
        student_id=student.id,
        offer_id=offer.id,
        statut=ApplicationStatus.RECUE.value,
        score_matching=matching.score,
    )
    db.add(application)
    db.flush()

    db.add(
        ApplicationStatusHistory(
            application_id=application.id,
            from_status=None,
            to_status=ApplicationStatus.RECUE.value,
            changed_by_user_id=student.user_id,
            note="Candidature soumise.",
        )
    )
    db.commit()

    loaded = db.scalar(
        _load_application_query()
        .where(Application.id == application.id)
        .execution_options(populate_existing=True)
    )
    assert loaded is not None
    return build_application_student_out(loaded)


def list_student_applications(
    db: Session,
    student: Student,
    *,
    q: str | None = None,
    statut: ApplicationStatus | None = None,
) -> list[ApplicationStudentOut]:
    stmt = _load_application_query().where(Application.student_id == student.id)
    if statut is not None:
        stmt = stmt.where(Application.statut == statut.value)

    apps = list(db.scalars(stmt.order_by(Application.date_candidature.desc())).all())
    if q and q.strip():
        needle = q.strip().lower()
        apps = [
            a
            for a in apps
            if needle in a.offer.titre.lower() or needle in a.offer.company.nom.lower()
        ]
    return [build_application_student_out(a) for a in apps]


def get_student_application(
    db: Session, student: Student, application_id: int
) -> ApplicationStudentOut:
    app_obj = db.scalar(_load_application_query().where(Application.id == application_id))
    if app_obj is None:
        raise NotFoundException("Application not found.", code="APPLICATION_NOT_FOUND")
    if app_obj.student_id != student.id:
        raise ForbiddenException(
            "You do not have permission to view another student's application.",
            code="APPLICATION_FORBIDDEN",
        )
    return build_application_student_out(app_obj)


def list_company_applications(
    db: Session,
    company: Company,
    *,
    offer_id: int | None = None,
    statut: ApplicationStatus | None = None,
    sort_by: str = "score_desc",
) -> list[ApplicationCompanyOut]:
    stmt = (
        _load_application_query()
        .join(Offer, Application.offer_id == Offer.id)
        .where(Offer.company_id == company.id)
    )
    if offer_id is not None:
        offer = db.get(Offer, offer_id)
        if offer is None:
            raise NotFoundException("Offer not found.", code="OFFER_NOT_FOUND")
        if offer.company_id != company.id:
            raise ForbiddenException(
                "You do not have permission to view applications for another company's offer.",
                code="OFFER_OWNERSHIP_REQUIRED",
            )
        stmt = stmt.where(Application.offer_id == offer_id)
    if statut is not None:
        stmt = stmt.where(Application.statut == statut.value)

    if sort_by == "recent":
        stmt = stmt.order_by(Application.date_candidature.desc())
    elif sort_by == "score_asc":
        stmt = stmt.order_by(Application.score_matching.asc(), Application.date_candidature.desc())
    else:
        stmt = stmt.order_by(Application.score_matching.desc(), Application.date_candidature.desc())

    apps = list(db.scalars(stmt).all())
    return [build_application_company_out(a) for a in apps]


def get_company_application_detail(
    db: Session, company: Company, application_id: int
) -> ApplicationCompanyDetailOut:
    app_obj = db.scalar(_load_application_query().where(Application.id == application_id))
    if app_obj is None:
        raise NotFoundException("Application not found.", code="APPLICATION_NOT_FOUND")
    if app_obj.offer.company_id != company.id:
        raise ForbiddenException(
            "Only the company that owns this offer can view the application and CV.",
            code="APPLICATION_OWNERSHIP_REQUIRED",
        )
    return build_application_company_detail_out(db, app_obj)


def change_application_status(
    db: Session,
    company: Company,
    application_id: int,
    payload: ApplicationStatusUpdateRequest,
) -> ApplicationCompanyDetailOut:
    """Apply strict state transitions from uml3.svg with ownership verification and audit log."""
    app_obj = db.scalar(_load_application_query().where(Application.id == application_id))
    if app_obj is None:
        raise NotFoundException("Application not found.", code="APPLICATION_NOT_FOUND")
    if app_obj.offer.company_id != company.id:
        raise ForbiddenException(
            "Only the company that owns this offer can change the application status.",
            code="APPLICATION_OWNERSHIP_REQUIRED",
        )

    current_status = ApplicationStatus(app_obj.statut)
    new_status = payload.statut

    if current_status in TERMINAL_APPLICATION_STATUSES:
        raise ConflictException(
            f"Application is already in terminal state '{current_status.value}' and cannot be modified.",
            code="TERMINAL_STATE",
        )

    allowed = ALLOWED_APPLICATION_TRANSITIONS[current_status]
    if new_status not in allowed:
        allowed_list = ", ".join(s.value for s in allowed) or "none"
        raise ConflictException(
            f"Illegal status transition from '{current_status.value}' to '{new_status.value}'. "
            f"Allowed next status(es): {allowed_list}.",
            code="INVALID_STATUS_TRANSITION",
            extra={
                "current_status": current_status.value,
                "requested_status": new_status.value,
                "allowed_next_statuses": [s.value for s in allowed],
            },
        )

    app_obj.statut = new_status.value
    db.add(
        ApplicationStatusHistory(
            application_id=app_obj.id,
            from_status=current_status.value,
            to_status=new_status.value,
            changed_by_user_id=company.user_id,
            note=payload.note,
        )
    )
    db.commit()

    refreshed = db.scalar(
        _load_application_query()
        .where(Application.id == application_id)
        .execution_options(populate_existing=True)
    )
    assert refreshed is not None
    return build_application_company_detail_out(db, refreshed)
