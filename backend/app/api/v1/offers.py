"""Internship offers, matching, and university eligibility endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import (
    get_current_company,
    get_current_student,
    get_optional_current_student,
    get_optional_current_user,
)
from app.core.exceptions import NotFoundException
from app.models.application import Application
from app.models.company import Company
from app.models.student import Student
from app.models.user import User
from app.schemas.offer import (
    EligibilityResultOut,
    OfferCreateRequest,
    OfferListResponse,
    OfferOut,
    OfferUpdateRequest,
)
from app.services import cv_service, eligibility_service, offer_service
from app.utils.enums import InternshipType, OfferStatus, UserRole

router = APIRouter(tags=["Offers"])


@router.post(
    "/offers",
    response_model=OfferOut,
    status_code=status.HTTP_201_CREATED,
    summary="Publish or draft a new internship offer (company only)",
)
def create_offer(
    payload: OfferCreateRequest,
    current_company: Annotated[Company, Depends(get_current_company)],
    db: Annotated[Session, Depends(get_db)],
) -> OfferOut:
    return offer_service.create_offer(db, current_company, payload)


@router.get(
    "/offers",
    response_model=OfferListResponse,
    summary="Search, filter, sort, and paginate published internship offers",
)
def list_offers(
    db: Annotated[Session, Depends(get_db)],
    student: Annotated[Student | None, Depends(get_optional_current_student)],
    q: str | None = Query(default=None, description="Search in title, description, company, or skill"),
    wilaya: str | None = Query(default=None),
    type_stage: InternshipType | None = Query(default=None),
    skill_ids: list[int] | None = Query(default=None),
    eligible_only: bool = Query(default=False),
    sort_by: str = Query(
        default="recent",
        pattern="^(recent|score_desc|eligible_first|deadline_asc)$",
    ),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> OfferListResponse:
    return offer_service.list_public_offers(
        db,
        student=student,
        q=q,
        wilaya=wilaya,
        type_stage=type_stage,
        skill_ids=skill_ids,
        eligible_only=eligible_only,
        sort_by=sort_by,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/companies/me/offers",
    response_model=OfferListResponse,
    summary="List all offers owned by the authenticated company",
)
def list_my_company_offers(
    current_company: Annotated[Company, Depends(get_current_company)],
    db: Annotated[Session, Depends(get_db)],
    q: str | None = Query(default=None),
    statut: OfferStatus | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> OfferListResponse:
    return offer_service.list_company_offers(
        db, current_company, q=q, statut=statut, page=page, page_size=page_size
    )


@router.get(
    "/offers/{offer_id}",
    response_model=OfferOut,
    summary="Get offer details (enriched with matching & eligibility for authenticated students)",
)
def get_offer(
    offer_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User | None, Depends(get_optional_current_user)],
    student: Annotated[Student | None, Depends(get_optional_current_student)],
) -> OfferOut:
    offer = offer_service.get_offer_or_404(db, offer_id)

    # Draft offers are only visible to the owning company.
    if offer.statut == OfferStatus.DRAFT.value:
        is_owner = False
        if current_user and current_user.role == UserRole.COMPANY.value:
            company = db.scalar(select(Company).where(Company.user_id == current_user.id))
            is_owner = company is not None and company.id == offer.company_id
        if not is_owner:
            raise NotFoundException("Offer not found.", code="OFFER_NOT_FOUND")

    applied_ids: set[int] | None = None
    cv_ready: bool | None = None
    if student is not None:
        applied = db.scalar(
            select(Application.id).where(
                Application.student_id == student.id, Application.offer_id == offer.id
            )
        )
        applied_ids = {offer.id} if applied is not None else set()
        cv_ready = cv_service.evaluate_cv_completeness(student).is_complete

    app_count: int | None = None
    if current_user and current_user.role == UserRole.COMPANY.value:
        company = db.scalar(select(Company).where(Company.user_id == current_user.id))
        if company and company.id == offer.company_id:
            app_count = (
                db.scalar(
                    select(func.count(Application.id)).where(Application.offer_id == offer.id)
                )
                or 0
            )

    return offer_service.build_offer_out(
        offer,
        student=student,
        applied_offer_ids=applied_ids,
        applications_count=app_count,
        cv_ready=cv_ready,
    )


@router.patch(
    "/offers/{offer_id}",
    response_model=OfferOut,
    summary="Update an offer owned by the authenticated company",
)
def update_offer(
    offer_id: int,
    payload: OfferUpdateRequest,
    current_company: Annotated[Company, Depends(get_current_company)],
    db: Annotated[Session, Depends(get_db)],
) -> OfferOut:
    return offer_service.update_offer(db, current_company, offer_id, payload)


@router.patch(
    "/offers/{offer_id}/close",
    response_model=OfferOut,
    summary="Close an offer so it no longer accepts new applications",
)
def close_offer(
    offer_id: int,
    current_company: Annotated[Company, Depends(get_current_company)],
    db: Annotated[Session, Depends(get_db)],
) -> OfferOut:
    return offer_service.close_offer(db, current_company, offer_id)


@router.delete(
    "/offers/{offer_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an offer owned by the authenticated company",
)
def delete_offer(
    offer_id: int,
    current_company: Annotated[Company, Depends(get_current_company)],
    db: Annotated[Session, Depends(get_db)],
) -> Response:
    offer_service.delete_offer(db, current_company, offer_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/offers/{offer_id}/eligibility",
    response_model=EligibilityResultOut,
    summary="Check whether the authenticated student's university is eligible for this offer (uml6.svg)",
)
def check_offer_eligibility(
    offer_id: int,
    current_student: Annotated[Student, Depends(get_current_student)],
    db: Annotated[Session, Depends(get_db)],
) -> EligibilityResultOut:
    offer = offer_service.get_offer_or_404(db, offer_id)
    return eligibility_service.check_university_eligibility(current_student, offer)
