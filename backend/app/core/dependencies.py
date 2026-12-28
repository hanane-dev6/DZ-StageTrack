"""FastAPI authentication and role-based authorization dependencies."""

from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.database import get_db
from app.core.exceptions import ForbiddenException, UnauthorizedException
from app.core.security import TOKEN_TYPE_ACCESS, decode_token
from app.models.company import Company
from app.models.student import Student
from app.models.user import User
from app.utils.enums import UserRole

bearer_scheme = HTTPBearer(auto_error=False)


def _extract_user_from_token(token: str, db: Session) -> User:
    try:
        payload = decode_token(token, expected_type=TOKEN_TYPE_ACCESS)
        user_id = int(payload["sub"])
    except (jwt.ExpiredSignatureError):
        raise UnauthorizedException("Access token has expired.", code="TOKEN_EXPIRED")
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise UnauthorizedException("Invalid authentication token.", code="INVALID_TOKEN")

    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise UnauthorizedException("User account not found or inactive.", code="USER_INACTIVE")
    return user


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    """Require a valid Bearer JWT access token and return the active User."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise UnauthorizedException("Missing Bearer authentication token.", code="MISSING_TOKEN")
    return _extract_user_from_token(credentials.credentials, db)


def get_optional_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> User | None:
    """Return the authenticated User if a valid token is provided, otherwise None."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        return None
    try:
        return _extract_user_from_token(credentials.credentials, db)
    except UnauthorizedException:
        return None


def get_current_student(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> Student:
    """Require STUDENT role and return the authenticated student's loaded profile."""
    if current_user.role != UserRole.STUDENT.value:
        raise ForbiddenException("Student access required.", code="STUDENT_ONLY")

    stmt = (
        select(Student)
        .options(
            selectinload(Student.user),
            selectinload(Student.university),
            selectinload(Student.speciality),
            selectinload(Student.skills),
            selectinload(Student.projects),
            selectinload(Student.experiences),
        )
        .where(Student.user_id == current_user.id)
    )
    student = db.scalar(stmt)
    if student is None:
        raise ForbiddenException("Student profile not found.", code="STUDENT_PROFILE_MISSING")
    return student


def get_optional_current_student(
    current_user: Annotated[User | None, Depends(get_optional_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> Student | None:
    """Return loaded Student profile if caller is an authenticated student, else None."""
    if current_user is None or current_user.role != UserRole.STUDENT.value:
        return None
    stmt = (
        select(Student)
        .options(
            selectinload(Student.university),
            selectinload(Student.speciality),
            selectinload(Student.skills),
        )
        .where(Student.user_id == current_user.id)
    )
    return db.scalar(stmt)


def get_current_company(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> Company:
    """Require COMPANY role and return the authenticated company's profile."""
    if current_user.role != UserRole.COMPANY.value:
        raise ForbiddenException("Company access required.", code="COMPANY_ONLY")

    stmt = (
        select(Company)
        .options(selectinload(Company.user))
        .where(Company.user_id == current_user.id)
    )
    company = db.scalar(stmt)
    if company is None:
        raise ForbiddenException("Company profile not found.", code="COMPANY_PROFILE_MISSING")
    return company
