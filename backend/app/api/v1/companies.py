"""Company profile endpoints (/api/v1/companies/*)."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_company
from app.models.company import Company
from app.schemas.company import CompanyOut, CompanyPublicProfileOut, CompanyUpdateRequest
from app.services import company_service

router = APIRouter(prefix="/companies", tags=["Companies"])


@router.get("/me", response_model=CompanyOut, summary="Get authenticated company profile")
def get_my_company(
    current_company: Annotated[Company, Depends(get_current_company)],
) -> CompanyOut:
    return company_service.build_company_out(current_company)


@router.patch("/me", response_model=CompanyOut, summary="Update authenticated company profile")
def update_my_company(
    payload: CompanyUpdateRequest,
    current_company: Annotated[Company, Depends(get_current_company)],
    db: Annotated[Session, Depends(get_db)],
) -> CompanyOut:
    return company_service.update_company_profile(db, current_company, payload)


@router.get(
    "/{company_id}/public-profile",
    response_model=CompanyPublicProfileOut,
    summary="View public company profile",
)
def get_company_public_profile(
    company_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> CompanyPublicProfileOut:
    return company_service.get_company_public_profile(db, company_id)
