"""Application lifecycle and status transition schemas (uml3.svg)."""

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.cv import CVOut
from app.schemas.offer import MatchingResultOut
from app.schemas.reference import UniversityOut
from app.utils.enums import ApplicationStatus, InternshipType, OfferStatus


class ApplicationStatusUpdateRequest(BaseModel):
    statut: ApplicationStatus
    note: str | None = Field(default=None, max_length=1000)


class ApplicationHistoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    from_status: str | None = None
    to_status: str
    changed_by_user_id: int | None = None
    note: str | None = None
    changed_at: datetime


class ApplicationOfferSummaryOut(BaseModel):
    id: int
    titre: str
    company_id: int
    company_name: str
    wilaya: str
    lieu: str
    duree: str
    date_limite: date
    type_stage: InternshipType
    statut: OfferStatus


class ApplicationStudentSummaryOut(BaseModel):
    id: int
    nom: str
    prenom: str
    email: str
    wilaya: str | None = None
    study_level: str | None = None
    university: UniversityOut | None = None
    speciality_name: str | None = None
    github_username: str | None = None


class ApplicationStudentOut(BaseModel):
    id: int
    offer_id: int
    offer: ApplicationOfferSummaryOut
    statut: ApplicationStatus
    status_label: str
    date_candidature: datetime
    updated_at: datetime
    score_matching: float
    matching: MatchingResultOut
    allowed_next_statuses: list[ApplicationStatus]
    history: list[ApplicationHistoryOut] = Field(default_factory=list)


class ApplicationCompanyOut(BaseModel):
    id: int
    offer_id: int
    offer_titre: str
    offer_statut: OfferStatus
    student: ApplicationStudentSummaryOut
    statut: ApplicationStatus
    status_label: str
    date_candidature: datetime
    updated_at: datetime
    score_matching: float
    allowed_next_statuses: list[ApplicationStatus]


class ApplicationCompanyDetailOut(BaseModel):
    id: int
    offer_id: int
    offer: ApplicationOfferSummaryOut
    statut: ApplicationStatus
    status_label: str
    date_candidature: datetime
    updated_at: datetime
    score_matching: float
    matching: MatchingResultOut
    allowed_next_statuses: list[ApplicationStatus]
    cv: CVOut
    history: list[ApplicationHistoryOut] = Field(default_factory=list)
