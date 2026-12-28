"""Structured CV, project, experience, and completeness schemas."""

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.github import GithubSyncResultOut
from app.schemas.reference import SkillOut, SpecialityOut, UniversityOut


class ProjectBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=1, max_length=4000)
    technologies: list[str] = Field(default_factory=list)
    project_type: str = Field(default="Projet universitaire", min_length=1, max_length=80)
    start_date: date | None = None
    end_date: date | None = None

    @model_validator(mode="after")
    def validate_dates(self) -> "ProjectBase":
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("end_date cannot be earlier than start_date.")
        return self


class ProjectCreateRequest(ProjectBase):
    pass


class ProjectUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, min_length=1, max_length=4000)
    technologies: list[str] | None = None
    project_type: str | None = Field(default=None, min_length=1, max_length=80)
    start_date: date | None = None
    end_date: date | None = None

    @model_validator(mode="after")
    def validate_dates(self) -> "ProjectUpdateRequest":
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("end_date cannot be earlier than start_date.")
        return self


class ProjectOut(ProjectBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    student_id: int
    created_at: datetime
    updated_at: datetime


class ExperienceBase(BaseModel):
    position: str = Field(..., min_length=1, max_length=200)
    organization: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=1, max_length=4000)
    start_date: date | None = None
    end_date: date | None = None

    @model_validator(mode="after")
    def validate_dates(self) -> "ExperienceBase":
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("end_date cannot be earlier than start_date.")
        return self


class ExperienceCreateRequest(ExperienceBase):
    pass


class ExperienceUpdateRequest(BaseModel):
    position: str | None = Field(default=None, min_length=1, max_length=200)
    organization: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, min_length=1, max_length=4000)
    start_date: date | None = None
    end_date: date | None = None

    @model_validator(mode="after")
    def validate_dates(self) -> "ExperienceUpdateRequest":
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("end_date cannot be earlier than start_date.")
        return self


class ExperienceOut(ExperienceBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    student_id: int
    created_at: datetime
    updated_at: datetime


class StudentSkillAddRequest(BaseModel):
    skill_id: int | None = None
    nom: str | None = Field(default=None, min_length=1, max_length=100)

    @model_validator(mode="after")
    def check_identifier(self) -> "StudentSkillAddRequest":
        if self.skill_id is None and not self.nom:
            raise ValueError("Provide either skill_id or nom.")
        return self


class CVCompletenessOut(BaseModel):
    is_complete: bool
    completion_percentage: int
    missing_fields: list[str]
    message: str


class CVUpdateRequest(BaseModel):
    nom: str | None = Field(default=None, min_length=1, max_length=120)
    prenom: str | None = Field(default=None, min_length=1, max_length=120)
    bio: str | None = Field(default=None, max_length=3000)
    wilaya: str | None = Field(default=None, max_length=100)
    phone: str | None = Field(default=None, max_length=30)
    university_id: int | None = None
    speciality_id: int | None = None
    study_level: str | None = Field(default=None, max_length=40)
    github_username: str | None = Field(default=None, max_length=100)
    skill_ids: list[int] | None = None
    projects: list[ProjectCreateRequest] | None = None
    experiences: list[ExperienceCreateRequest] | None = None


class CVOut(BaseModel):
    student_id: int
    email: str
    nom: str
    prenom: str
    bio: str | None = None
    wilaya: str | None = None
    phone: str | None = None
    university: UniversityOut | None = None
    speciality: SpecialityOut | None = None
    study_level: str | None = None
    github_username: str | None = None
    github: GithubSyncResultOut | None = None
    skills: list[SkillOut] = Field(default_factory=list)
    projects: list[ProjectOut] = Field(default_factory=list)
    experiences: list[ExperienceOut] = Field(default_factory=list)
    completeness: CVCompletenessOut
    updated_at: datetime
