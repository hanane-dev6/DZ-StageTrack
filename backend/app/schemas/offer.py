"""Internship offer, matching score, and university eligibility schemas."""

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.reference import SkillOut, UniversityOut
from app.utils.enums import InternshipType, OfferStatus


class MatchingResultOut(BaseModel):
    score: float
    common_skills: list[str]
    missing_skills: list[str]
    total_required: int
    total_matched: int


class EligibilityResultOut(BaseModel):
    eligible: bool
    reason: str
    is_restricted: bool = False
    authorized_universities: list[UniversityOut] = Field(default_factory=list)


class OfferCompanySummaryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nom: str
    wilaya: str | None = None
    secteur_activite: str | None = None
    adresse: str | None = None
    description: str | None = None


class OfferCreateRequest(BaseModel):
    titre: str = Field(..., min_length=3, max_length=255)
    description: str = Field(..., min_length=10, max_length=6000)
    missions: str | None = Field(default=None, max_length=6000)
    lieu: str | None = Field(default=None, max_length=255)
    wilaya: str = Field(..., min_length=2, max_length=100)
    duree: str = Field(..., min_length=2, max_length=100)
    date_limite: date
    type_stage: InternshipType = InternshipType.STAGE
    statut: OfferStatus = OfferStatus.PUBLISHED
    required_skill_ids: list[int] = Field(default_factory=list)
    authorized_university_ids: list[int] = Field(default_factory=list)


class OfferUpdateRequest(BaseModel):
    titre: str | None = Field(default=None, min_length=3, max_length=255)
    description: str | None = Field(default=None, min_length=10, max_length=6000)
    missions: str | None = Field(default=None, max_length=6000)
    lieu: str | None = Field(default=None, max_length=255)
    wilaya: str | None = Field(default=None, min_length=2, max_length=100)
    duree: str | None = Field(default=None, min_length=2, max_length=100)
    date_limite: date | None = None
    type_stage: InternshipType | None = None
    statut: OfferStatus | None = None
    required_skill_ids: list[int] | None = None
    authorized_university_ids: list[int] | None = None


class OfferOut(BaseModel):
    id: int
    company_id: int
    company: OfferCompanySummaryOut
    titre: str
    description: str
    missions: str | None = None
    lieu: str
    wilaya: str
    duree: str
    date_limite: date
    type_stage: InternshipType
    statut: OfferStatus
    is_expired: bool
    is_restricted: bool
    required_skills: list[SkillOut] = Field(default_factory=list)
    authorized_universities: list[UniversityOut] = Field(default_factory=list)
    applications_count: int | None = None
    matching: MatchingResultOut | None = None
    eligibility: EligibilityResultOut | None = None
    already_applied: bool | None = None
    cv_ready: bool | None = None
    created_at: datetime
    updated_at: datetime


class OfferListResponse(BaseModel):
    items: list[OfferOut]
    total: int
    eligible_count: int | None = None
    page: int
    page_size: int
    total_pages: int
