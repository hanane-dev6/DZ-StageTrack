"""Authentication and registration schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

from app.utils.enums import UserRole


def _validate_password_strength(value: str) -> str:
    if len(value) < 8:
        raise ValueError("Password must be at least 8 characters long.")
    if len(value) > 128:
        raise ValueError("Password must not exceed 128 characters.")
    return value


class StudentRegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    password_confirm: str | None = None
    prenom: str = Field(..., min_length=1, max_length=120)
    nom: str = Field(..., min_length=1, max_length=120)
    university_id: int | None = None
    speciality_id: int | None = None
    study_level: str | None = Field(default=None, max_length=40)
    wilaya: str | None = Field(default=None, max_length=100)
    phone: str | None = Field(default=None, max_length=30)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: EmailStr) -> str:
        return str(v).strip().lower()

    @field_validator("password")
    @classmethod
    def check_password(cls, v: str) -> str:
        return _validate_password_strength(v)

    @model_validator(mode="after")
    def check_passwords_match(self) -> "StudentRegisterRequest":
        if self.password_confirm is not None and self.password != self.password_confirm:
            raise ValueError("Passwords do not match.")
        return self


class CompanyRegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    password_confirm: str | None = None
    nom: str = Field(..., min_length=1, max_length=200)
    recruiter_first_name: str | None = Field(default=None, max_length=120)
    recruiter_last_name: str | None = Field(default=None, max_length=120)
    wilaya: str | None = Field(default=None, max_length=100)
    secteur_activite: str | None = Field(default=None, max_length=150)
    adresse: str | None = Field(default=None, max_length=255)
    description: str | None = None
    professional_email: EmailStr | None = None

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: EmailStr) -> str:
        return str(v).strip().lower()

    @field_validator("password")
    @classmethod
    def check_password(cls, v: str) -> str:
        return _validate_password_strength(v)

    @model_validator(mode="after")
    def check_passwords_match(self) -> "CompanyRegisterRequest":
        if self.password_confirm is not None and self.password != self.password_confirm:
            raise ValueError("Passwords do not match.")
        return self


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: EmailStr) -> str:
        return str(v).strip().lower()


class RefreshRequest(BaseModel):
    refresh_token: str = Field(..., min_length=10)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: UserRole
    is_active: bool
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserOut


class AuthMeResponse(BaseModel):
    user: UserOut
    profile_id: int | None = None
    display_name: str
    initials: str
