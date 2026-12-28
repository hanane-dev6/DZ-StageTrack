"""Database-backed dashboard endpoints for students and companies."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_company, get_current_student
from app.models.company import Company
from app.models.student import Student
from app.schemas.company import CompanyDashboardOut
from app.schemas.student import StudentDashboardOut
from app.services import dashboard_service

router = APIRouter(tags=["Dashboards"])


@router.get(
    "/students/me/dashboard",
    response_model=StudentDashboardOut,
    summary="Get real PostgreSQL-backed student dashboard",
)
def student_dashboard(
    current_student: Annotated[Student, Depends(get_current_student)],
    db: Annotated[Session, Depends(get_db)],
) -> StudentDashboardOut:
    return dashboard_service.get_student_dashboard(db, current_student)


@router.get(
    "/companies/me/dashboard",
    response_model=CompanyDashboardOut,
    summary="Get real PostgreSQL-backed company dashboard",
)
def company_dashboard(
    current_company: Annotated[Company, Depends(get_current_company)],
    db: Annotated[Session, Depends(get_db)],
) -> CompanyDashboardOut:
    return dashboard_service.get_company_dashboard(db, current_company)
