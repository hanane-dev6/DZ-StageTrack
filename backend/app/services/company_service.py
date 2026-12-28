"""Company profile management service."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException
from app.models.company import Company
from app.models.offer import Offer
from app.schemas.company import CompanyOut, CompanyPublicProfileOut, CompanyUpdateRequest
from app.utils.enums import OfferStatus


def build_company_out(company: Company) -> CompanyOut:
    return CompanyOut(
        id=company.id,
        user_id=company.user_id,
        email=company.user.email,
        nom=company.nom,
        adresse=company.adresse,
        wilaya=company.wilaya,
        secteur_activite=company.secteur_activite,
        description=company.description,
        recruiter_first_name=company.recruiter_first_name,
        recruiter_last_name=company.recruiter_last_name,
        professional_email=company.professional_email,
        created_at=company.created_at,
        updated_at=company.updated_at,
    )


def update_company_profile(
    db: Session, company: Company, payload: CompanyUpdateRequest
) -> CompanyOut:
    """Update authenticated company's profile details."""
    data = payload.model_dump(exclude_unset=True)
    for field, value in data.items():
        if isinstance(value, str):
            value = value.strip()
        if field == "professional_email" and value:
            value = value.lower()
        setattr(company, field, value)

    db.commit()
    db.refresh(company)
    return build_company_out(company)


def get_company_public_profile(db: Session, company_id: int) -> CompanyPublicProfileOut:
    """Return public-facing company profile and active offer count."""
    company = db.get(Company, company_id)
    if company is None:
        raise NotFoundException("Company not found.", code="COMPANY_NOT_FOUND")

    active_count = (
        db.scalar(
            select(func.count(Offer.id)).where(
                Offer.company_id == company.id, Offer.statut == OfferStatus.PUBLISHED.value
            )
        )
        or 0
    )

    return CompanyPublicProfileOut(
        id=company.id,
        nom=company.nom,
        adresse=company.adresse,
        wilaya=company.wilaya,
        secteur_activite=company.secteur_activite,
        description=company.description,
        active_offers_count=active_count,
    )
