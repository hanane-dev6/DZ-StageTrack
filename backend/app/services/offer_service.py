"""Internship offer CRUD, ownership checks, search, filtering, and enrichment."""

from datetime import date
import math

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import ForbiddenException, NotFoundException
from app.models.application import Application
from app.models.company import Company
from app.models.offer import Offer
from app.models.skill import Skill
from app.models.student import Student
from app.models.university import University
from app.schemas.offer import (
    OfferCompanySummaryOut,
    OfferCreateRequest,
    OfferListResponse,
    OfferOut,
    OfferUpdateRequest,
)
from app.schemas.reference import SkillOut, UniversityOut
from app.services.cv_service import evaluate_cv_completeness
from app.services.eligibility_service import check_university_eligibility
from app.services.matching_service import compute_offer_matching
from app.utils.enums import InternshipType, OfferStatus


def _load_offer_query():
    return select(Offer).options(
        selectinload(Offer.company),
        selectinload(Offer.required_skills),
        selectinload(Offer.authorized_universities),
    )


def get_offer_or_404(db: Session, offer_id: int) -> Offer:
    offer = db.scalar(_load_offer_query().where(Offer.id == offer_id))
    if offer is None:
        raise NotFoundException("Offer not found.", code="OFFER_NOT_FOUND")
    return offer


def _ensure_company_owns_offer(company: Company, offer: Offer) -> None:
    if offer.company_id != company.id:
        raise ForbiddenException(
            "You do not have permission to modify another company's offer.",
            code="OFFER_OWNERSHIP_REQUIRED",
        )


def _resolve_skills(db: Session, skill_ids: list[int]) -> list[Skill]:
    unique_ids = list(dict.fromkeys(skill_ids))
    if not unique_ids:
        return []
    skills = list(db.scalars(select(Skill).where(Skill.id.in_(unique_ids))).all())
    found_ids = {s.id for s in skills}
    missing = [sid for sid in unique_ids if sid not in found_ids]
    if missing:
        raise NotFoundException(f"Unknown skill IDs: {missing}", code="SKILL_NOT_FOUND")
    return skills


def _resolve_universities(db: Session, university_ids: list[int]) -> list[University]:
    unique_ids = list(dict.fromkeys(university_ids))
    if not unique_ids:
        return []
    universities = list(db.scalars(select(University).where(University.id.in_(unique_ids))).all())
    found_ids = {u.id for u in universities}
    missing = [uid for uid in unique_ids if uid not in found_ids]
    if missing:
        raise NotFoundException(
            f"Unknown university IDs: {missing}", code="UNIVERSITY_NOT_FOUND"
        )
    return universities


def build_offer_out(
    offer: Offer,
    *,
    student: Student | None = None,
    applied_offer_ids: set[int] | None = None,
    applications_count: int | None = None,
    cv_ready: bool | None = None,
) -> OfferOut:
    matching = compute_offer_matching(student, offer) if student is not None else None
    eligibility = check_university_eligibility(student, offer) if student is not None else None
    already_applied = (
        offer.id in applied_offer_ids
        if applied_offer_ids is not None
        else None
    )
    return OfferOut(
        id=offer.id,
        company_id=offer.company_id,
        company=OfferCompanySummaryOut.model_validate(offer.company),
        titre=offer.titre,
        description=offer.description,
        missions=offer.missions,
        lieu=offer.lieu,
        wilaya=offer.wilaya,
        duree=offer.duree,
        date_limite=offer.date_limite,
        type_stage=InternshipType(offer.type_stage),
        statut=OfferStatus(offer.statut),
        is_expired=offer.date_limite < date.today(),
        is_restricted=len(offer.authorized_universities) > 0,
        required_skills=[SkillOut.model_validate(s) for s in offer.required_skills],
        authorized_universities=[
            UniversityOut.model_validate(u) for u in offer.authorized_universities
        ],
        applications_count=applications_count,
        matching=matching,
        eligibility=eligibility,
        already_applied=already_applied,
        cv_ready=cv_ready,
        created_at=offer.created_at,
        updated_at=offer.updated_at,
    )


def create_offer(db: Session, company: Company, payload: OfferCreateRequest) -> OfferOut:
    """Publish or draft a new internship offer owned by the company."""
    skills = _resolve_skills(db, payload.required_skill_ids)
    universities = _resolve_universities(db, payload.authorized_university_ids)

    offer = Offer(
        company_id=company.id,
        titre=payload.titre.strip(),
        description=payload.description.strip(),
        missions=payload.missions.strip() if payload.missions else None,
        lieu=(payload.lieu.strip() if payload.lieu else payload.wilaya.strip()),
        wilaya=payload.wilaya.strip(),
        duree=payload.duree.strip(),
        date_limite=payload.date_limite,
        type_stage=payload.type_stage.value,
        statut=payload.statut.value,
        required_skills=skills,
        authorized_universities=universities,
    )
    db.add(offer)
    db.commit()
    loaded = get_offer_or_404(db, offer.id)
    return build_offer_out(loaded, applications_count=0)


def update_offer(
    db: Session, company: Company, offer_id: int, payload: OfferUpdateRequest
) -> OfferOut:
    offer = get_offer_or_404(db, offer_id)
    _ensure_company_owns_offer(company, offer)

    update_data = payload.model_dump(
        exclude_unset=True, exclude={"required_skill_ids", "authorized_university_ids"}
    )
    for field, value in update_data.items():
        if isinstance(value, (InternshipType, OfferStatus)):
            value = value.value
        elif isinstance(value, str):
            value = value.strip()
        setattr(offer, field, value)

    if "required_skill_ids" in payload.model_fields_set and payload.required_skill_ids is not None:
        offer.required_skills = _resolve_skills(db, payload.required_skill_ids)

    if (
        "authorized_university_ids" in payload.model_fields_set
        and payload.authorized_university_ids is not None
    ):
        offer.authorized_universities = _resolve_universities(
            db, payload.authorized_university_ids
        )

    db.commit()
    loaded = get_offer_or_404(db, offer_id)
    app_count = (
        db.scalar(select(func.count(Application.id)).where(Application.offer_id == offer_id)) or 0
    )
    return build_offer_out(loaded, applications_count=app_count)


def close_offer(db: Session, company: Company, offer_id: int) -> OfferOut:
    offer = get_offer_or_404(db, offer_id)
    _ensure_company_owns_offer(company, offer)
    offer.statut = OfferStatus.CLOSED.value
    db.commit()
    loaded = get_offer_or_404(db, offer_id)
    app_count = (
        db.scalar(select(func.count(Application.id)).where(Application.offer_id == offer_id)) or 0
    )
    return build_offer_out(loaded, applications_count=app_count)


def delete_offer(db: Session, company: Company, offer_id: int) -> None:
    offer = get_offer_or_404(db, offer_id)
    _ensure_company_owns_offer(company, offer)
    db.delete(offer)
    db.commit()


def list_company_offers(
    db: Session,
    company: Company,
    *,
    q: str | None = None,
    statut: OfferStatus | None = None,
    page: int = 1,
    page_size: int = 20,
) -> OfferListResponse:
    stmt = _load_offer_query().where(Offer.company_id == company.id)
    if q and q.strip():
        like = f"%{q.strip()}%"
        stmt = stmt.where(Offer.titre.ilike(like))
    if statut is not None:
        stmt = stmt.where(Offer.statut == statut.value)

    offers = list(db.scalars(stmt.order_by(Offer.created_at.desc())).all())
    offer_ids = [o.id for o in offers]
    counts: dict[int, int] = {}
    if offer_ids:
        rows = db.execute(
            select(Application.offer_id, func.count(Application.id))
            .where(Application.offer_id.in_(offer_ids))
            .group_by(Application.offer_id)
        ).all()
        counts = {oid: cnt for oid, cnt in rows}

    total = len(offers)
    total_pages = max(1, math.ceil(total / page_size)) if total else 1
    start = (page - 1) * page_size
    page_items = offers[start : start + page_size]

    return OfferListResponse(
        items=[build_offer_out(o, applications_count=counts.get(o.id, 0)) for o in page_items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


def list_public_offers(
    db: Session,
    *,
    student: Student | None = None,
    q: str | None = None,
    wilaya: str | None = None,
    type_stage: InternshipType | None = None,
    skill_ids: list[int] | None = None,
    eligible_only: bool = False,
    sort_by: str = "recent",
    page: int = 1,
    page_size: int = 20,
) -> OfferListResponse:
    """List PUBLISHED offers with search, filtering, matching, eligibility, and sorting."""
    stmt = (
        _load_offer_query()
        .join(Company, Offer.company_id == Company.id)
        .where(Offer.statut == OfferStatus.PUBLISHED.value)
    )

    if q and q.strip():
        like = f"%{q.strip()}%"
        skill_subquery = (
            select(Offer.id)
            .join(Offer.required_skills)
            .where(Skill.nom.ilike(like))
        )
        stmt = stmt.where(
            or_(
                Offer.titre.ilike(like),
                Offer.description.ilike(like),
                Company.nom.ilike(like),
                Offer.id.in_(skill_subquery),
            )
        )

    if wilaya and wilaya.strip():
        stmt = stmt.where(Offer.wilaya.ilike(wilaya.strip()))

    if type_stage is not None:
        stmt = stmt.where(Offer.type_stage == type_stage.value)

    if skill_ids:
        skill_match_subquery = (
            select(Offer.id)
            .join(Offer.required_skills)
            .where(Skill.id.in_(skill_ids))
        )
        stmt = stmt.where(Offer.id.in_(skill_match_subquery))

    offers = list(db.scalars(stmt.order_by(Offer.created_at.desc())).unique().all())

    applied_ids: set[int] | None = None
    cv_ready: bool | None = None
    if student is not None:
        applied_ids = set(
            db.scalars(
                select(Application.offer_id).where(Application.student_id == student.id)
            ).all()
        )
        cv_ready = evaluate_cv_completeness(student).is_complete

    enriched = [
        build_offer_out(
            offer,
            student=student,
            applied_offer_ids=applied_ids,
            cv_ready=cv_ready,
        )
        for offer in offers
    ]

    eligible_count: int | None = None
    if student is not None:
        eligible_count = sum(1 for item in enriched if item.eligibility and item.eligibility.eligible)
        if eligible_only:
            enriched = [item for item in enriched if item.eligibility and item.eligibility.eligible]

    # Sorting options: eligible_first, score_desc, deadline_asc, recent
    if sort_by == "eligible_first" and student is not None:
        enriched.sort(
            key=lambda x: (
                1 if (x.eligibility and x.eligibility.eligible) else 0,
                x.matching.score if x.matching else 0.0,
                x.created_at.timestamp(),
            ),
            reverse=True,
        )
    elif sort_by == "score_desc" and student is not None:
        enriched.sort(
            key=lambda x: (
                x.matching.score if x.matching else 0.0,
                1 if (x.eligibility and x.eligibility.eligible) else 0,
                x.created_at.timestamp(),
            ),
            reverse=True,
        )
    elif sort_by == "deadline_asc":
        enriched.sort(key=lambda x: x.date_limite)
    else:
        enriched.sort(key=lambda x: x.created_at, reverse=True)

    total = len(enriched)
    total_pages = max(1, math.ceil(total / page_size)) if total else 1
    start = (page - 1) * page_size
    page_items = enriched[start : start + page_size]

    return OfferListResponse(
        items=page_items,
        total=total,
        eligible_count=eligible_count,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )
