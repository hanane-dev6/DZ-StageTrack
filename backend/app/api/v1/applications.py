"""Application submission, tracking, review, and uml3.svg state transition endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_company, get_current_student
from app.models.company import Company
from app.models.student import Student
from app.schemas.application import (
    ApplicationCompanyDetailOut,
    ApplicationCompanyOut,
    ApplicationStatusUpdateRequest,
    ApplicationStudentOut,
)
from app.services import application_service
from app.utils.enums import ApplicationStatus

router = APIRouter(tags=["Applications"])


@router.post(
    "/offers/{offer_id}/apply",
    response_model=ApplicationStudentOut,
    status_code=status.HTTP_201_CREATED,
    summary="Apply to a published internship offer (student only)",
)
def apply_to_offer(
    offer_id: int,
    current_student: Annotated[Student, Depends(get_current_student)],
    db: Annotated[Session, Depends(get_db)],
) -> ApplicationStudentOut:
    return application_service.apply_to_offer(db, current_student, offer_id)


@router.get(
    "/students/me/applications",
    response_model=list[ApplicationStudentOut],
    summary="List applications submitted by the authenticated student",
)
def list_my_applications(
    current_student: Annotated[Student, Depends(get_current_student)],
    db: Annotated[Session, Depends(get_db)],
    q: str | None = Query(default=None),
    statut: ApplicationStatus | None = Query(default=None),
) -> list[ApplicationStudentOut]:
    return application_service.list_student_applications(db, current_student, q=q, statut=statut)


@router.get(
    "/students/me/applications/{application_id}",
    response_model=ApplicationStudentOut,
    summary="Get details and status history of one student application",
)
def get_my_application_detail(
    application_id: int,
    current_student: Annotated[Student, Depends(get_current_student)],
    db: Annotated[Session, Depends(get_db)],
) -> ApplicationStudentOut:
    return application_service.get_student_application(db, current_student, application_id)


@router.get(
    "/companies/me/applications",
    response_model=list[ApplicationCompanyOut],
    summary="List all applications received across the company's offers",
)
def list_company_applications(
    current_company: Annotated[Company, Depends(get_current_company)],
    db: Annotated[Session, Depends(get_db)],
    offer_id: int | None = Query(default=None),
    statut: ApplicationStatus | None = Query(default=None),
    sort_by: str = Query(default="score_desc", pattern="^(score_desc|score_asc|recent)$"),
) -> list[ApplicationCompanyOut]:
    return application_service.list_company_applications(
        db, current_company, offer_id=offer_id, statut=statut, sort_by=sort_by
    )


@router.get(
    "/companies/me/offers/{offer_id}/applications",
    response_model=list[ApplicationCompanyOut],
    summary="List applications received for a specific company offer",
)
def list_offer_applications(
    offer_id: int,
    current_company: Annotated[Company, Depends(get_current_company)],
    db: Annotated[Session, Depends(get_db)],
    statut: ApplicationStatus | None = Query(default=None),
    sort_by: str = Query(default="score_desc", pattern="^(score_desc|score_asc|recent)$"),
) -> list[ApplicationCompanyOut]:
    return application_service.list_company_applications(
        db, current_company, offer_id=offer_id, statut=statut, sort_by=sort_by
    )


@router.get(
    "/companies/me/applications/{application_id}",
    response_model=ApplicationCompanyDetailOut,
    summary="Consult an applicant's CV, matching breakdown, and status history",
)
def get_company_application_detail(
    application_id: int,
    current_company: Annotated[Company, Depends(get_current_company)],
    db: Annotated[Session, Depends(get_db)],
) -> ApplicationCompanyDetailOut:
    return application_service.get_company_application_detail(db, current_company, application_id)


@router.patch(
    "/companies/me/applications/{application_id}/status",
    response_model=ApplicationCompanyDetailOut,
    summary="Transition an application's status strictly following uml3.svg",
)
def update_application_status(
    application_id: int,
    payload: ApplicationStatusUpdateRequest,
    current_company: Annotated[Company, Depends(get_current_company)],
    db: Annotated[Session, Depends(get_db)],
) -> ApplicationCompanyDetailOut:
    return application_service.change_application_status(
        db, current_company, application_id, payload
    )
