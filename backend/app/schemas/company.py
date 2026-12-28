"""Company profile and dashboard schemas."""

from datetime import date, datetime

from pydantic import BaseModel, EmailStr, Field

from app.schemas.application import ApplicationCompanyOut
from app.utils.enums import OfferStatus


class CompanyUpdateRequest(BaseModel):
    nom: str | None = Field(default=None, min_length=1, max_length=200)
    adresse: str | None = Field(default=None, max_length=255)
    wilaya: str | None = Field(default=None, max_length=100)
    secteur_activite: str | None = Field(default=None, max_length=150)
    description: str | None = Field(default=None, max_length=4000)
    recruiter_first_name: str | None = Field(default=None, max_length=120)
    recruiter_last_name: str | None = Field(default=None, max_length=120)
    professional_email: EmailStr | None = None


class CompanyOut(BaseModel):
    id: int
    user_id: int
    email: str
    nom: str
    adresse: str | None = None
    wilaya: str | None = None
    secteur_activite: str | None = None
    description: str | None = None
    recruiter_first_name: str | None = None
    recruiter_last_name: str | None = None
    professional_email: str | None = None
    created_at: datetime
    updated_at: datetime


class CompanyPublicProfileOut(BaseModel):
    id: int
    nom: str
    adresse: str | None = None
    wilaya: str | None = None
    secteur_activite: str | None = None
    description: str | None = None
    active_offers_count: int = 0


class CompanyOfferStatOut(BaseModel):
    id: int
    titre: str
    wilaya: str
    duree: str
    statut: OfferStatus
    date_limite: date
    applications_count: int


class CompanyDashboardStatsOut(BaseModel):
    active_offers: int
    draft_offers: int
    closed_offers: int
    total_applications: int
    received_applications: int
    under_review_applications: int
    interview_applications: int
    accepted_applications: int
    rejected_applications: int


class CompanyDashboardOut(BaseModel):
    company_id: int
    nom: str
    stats: CompanyDashboardStatsOut
    offer_statistics: list[CompanyOfferStatOut] = Field(default_factory=list)
    recent_applications: list[ApplicationCompanyOut] = Field(default_factory=list)
