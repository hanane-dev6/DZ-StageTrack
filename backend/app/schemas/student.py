"""Student profile and dashboard schemas."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.application import ApplicationStudentOut
from app.schemas.cv import CVCompletenessOut, ExperienceOut, ProjectOut
from app.schemas.github import GithubSyncResultOut
from app.schemas.offer import OfferOut
from app.schemas.reference import SkillOut, SpecialityOut, UniversityOut


class StudentUpdateRequest(BaseModel):
    nom: str | None = Field(default=None, min_length=1, max_length=120)
    prenom: str | None = Field(default=None, min_length=1, max_length=120)
    github_username: str | None = Field(default=None, max_length=100)
    bio: str | None = Field(default=None, max_length=3000)
    wilaya: str | None = Field(default=None, max_length=100)
    phone: str | None = Field(default=None, max_length=30)
    university_id: int | None = None
    speciality_id: int | None = None
    study_level: str | None = Field(default=None, max_length=40)


class StudentOut(BaseModel):
    id: int
    user_id: int
    email: str
    nom: str
    prenom: str
    github_username: str | None = None
    github: GithubSyncResultOut | None = None
    bio: str | None = None
    wilaya: str | None = None
    phone: str | None = None
    university: UniversityOut | None = None
    speciality: SpecialityOut | None = None
    study_level: str | None = None
    skills: list[SkillOut] = Field(default_factory=list)
    cv_completeness: CVCompletenessOut
    created_at: datetime
    updated_at: datetime


class StudentPublicProfileOut(BaseModel):
    """Information visible to a company receiving an application from this student."""

    id: int
    nom: str
    prenom: str
    email: str
    bio: str | None = None
    wilaya: str | None = None
    university: UniversityOut | None = None
    speciality: SpecialityOut | None = None
    study_level: str | None = None
    github_username: str | None = None
    github: GithubSyncResultOut | None = None
    skills: list[SkillOut] = Field(default_factory=list)
    projects: list[ProjectOut] = Field(default_factory=list)
    experiences: list[ExperienceOut] = Field(default_factory=list)


class StudentDashboardStatsOut(BaseModel):
    total_applications: int
    received_count: int
    under_review_count: int
    interview_count: int
    accepted_count: int
    rejected_count: int


class StudentDashboardOut(BaseModel):
    student_id: int
    prenom: str
    nom: str
    stats: StudentDashboardStatsOut
    cv_completeness: CVCompletenessOut
    skills: list[SkillOut] = Field(default_factory=list)
    recommended_offers: list[OfferOut] = Field(default_factory=list)
    recent_applications: list[ApplicationStudentOut] = Field(default_factory=list)
