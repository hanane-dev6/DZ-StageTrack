"""Authentication, registration, login, and token refresh service."""

import jwt
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import ConflictException, NotFoundException, UnauthorizedException
from app.core.security import (
    TOKEN_TYPE_REFRESH,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.company import Company
from app.models.speciality import Speciality
from app.models.student import Student
from app.models.university import University
from app.models.user import User
from app.schemas.auth import (
    AuthMeResponse,
    CompanyRegisterRequest,
    LoginRequest,
    StudentRegisterRequest,
    TokenResponse,
    UserOut,
)
from app.utils.enums import UserRole


def _build_token_response(user: User) -> TokenResponse:
    settings = get_settings()
    return TokenResponse(
        access_token=create_access_token(user_id=user.id, role=user.role, email=user.email),
        refresh_token=create_refresh_token(user_id=user.id, role=user.role, email=user.email),
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserOut.model_validate(user),
    )


def register_student(db: Session, payload: StudentRegisterRequest) -> TokenResponse:
    """Register a new student user and create their linked Student profile atomically."""
    if db.scalar(select(User).where(User.email == payload.email)) is not None:
        raise ConflictException("An account with this email already exists.", code="EMAIL_EXISTS")

    if payload.university_id is not None and db.get(University, payload.university_id) is None:
        raise NotFoundException("University not found.", code="UNIVERSITY_NOT_FOUND")
    if payload.speciality_id is not None and db.get(Speciality, payload.speciality_id) is None:
        raise NotFoundException("Speciality not found.", code="SPECIALITY_NOT_FOUND")

    user = User(
        email=payload.email,
        password_hash=hash_password(payload.password),
        role=UserRole.STUDENT.value,
        is_active=True,
    )
    db.add(user)
    db.flush()

    student = Student(
        user_id=user.id,
        nom=payload.nom.strip(),
        prenom=payload.prenom.strip(),
        university_id=payload.university_id,
        speciality_id=payload.speciality_id,
        study_level=payload.study_level.strip() if payload.study_level else None,
        wilaya=payload.wilaya.strip() if payload.wilaya else None,
        phone=payload.phone.strip() if payload.phone else None,
    )
    db.add(student)
    db.commit()
    db.refresh(user)
    return _build_token_response(user)


def register_company(db: Session, payload: CompanyRegisterRequest) -> TokenResponse:
    """Register a new company user and create their linked Company profile atomically."""
    if db.scalar(select(User).where(User.email == payload.email)) is not None:
        raise ConflictException("An account with this email already exists.", code="EMAIL_EXISTS")

    user = User(
        email=payload.email,
        password_hash=hash_password(payload.password),
        role=UserRole.COMPANY.value,
        is_active=True,
    )
    db.add(user)
    db.flush()

    company = Company(
        user_id=user.id,
        nom=payload.nom.strip(),
        recruiter_first_name=(
            payload.recruiter_first_name.strip() if payload.recruiter_first_name else None
        ),
        recruiter_last_name=(
            payload.recruiter_last_name.strip() if payload.recruiter_last_name else None
        ),
        wilaya=payload.wilaya.strip() if payload.wilaya else None,
        secteur_activite=payload.secteur_activite.strip() if payload.secteur_activite else None,
        adresse=payload.adresse.strip() if payload.adresse else None,
        description=payload.description.strip() if payload.description else None,
        professional_email=str(payload.professional_email).strip().lower()
        if payload.professional_email
        else payload.email,
    )
    db.add(company)
    db.commit()
    db.refresh(user)
    return _build_token_response(user)


def login_user(db: Session, payload: LoginRequest) -> TokenResponse:
    """Authenticate a user by email and Argon2id password hash."""
    user = db.scalar(select(User).where(User.email == payload.email))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise UnauthorizedException("Invalid email or password.", code="INVALID_CREDENTIALS")
    if not user.is_active:
        raise UnauthorizedException("This account has been deactivated.", code="ACCOUNT_INACTIVE")
    return _build_token_response(user)


def refresh_access_token(db: Session, refresh_token: str) -> TokenResponse:
    """Validate a refresh token and issue a fresh token pair."""
    try:
        payload = decode_token(refresh_token, expected_type=TOKEN_TYPE_REFRESH)
        user_id = int(payload["sub"])
    except jwt.ExpiredSignatureError:
        raise UnauthorizedException("Refresh token has expired.", code="REFRESH_TOKEN_EXPIRED")
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise UnauthorizedException("Invalid refresh token.", code="INVALID_REFRESH_TOKEN")

    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise UnauthorizedException("User account not found or inactive.", code="USER_INACTIVE")
    return _build_token_response(user)


def get_auth_me(db: Session, user: User) -> AuthMeResponse:
    """Return authenticated user metadata along with profile display name and initials."""
    profile_id: int | None = None
    display_name = user.email
    initials = user.email[:2].upper()

    if user.role == UserRole.STUDENT.value:
        student = db.scalar(select(Student).where(Student.user_id == user.id))
        if student:
            profile_id = student.id
            display_name = f"{student.prenom} {student.nom}".strip()
            initials = f"{student.prenom[:1]}{student.nom[:1]}".upper()
    elif user.role == UserRole.COMPANY.value:
        company = db.scalar(select(Company).where(Company.user_id == user.id))
        if company:
            profile_id = company.id
            display_name = company.nom
            words = [w for w in company.nom.split() if w]
            initials = (
                f"{words[0][:1]}{words[1][:1]}".upper()
                if len(words) >= 2
                else company.nom[:2].upper()
            )

    return AuthMeResponse(
        user=UserOut.model_validate(user),
        profile_id=profile_id,
        display_name=display_name,
        initials=initials,
    )
