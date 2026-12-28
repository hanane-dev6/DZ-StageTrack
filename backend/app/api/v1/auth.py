"""Authentication endpoints (/api/v1/auth/*)."""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.rate_limit import limit_auth_requests
from app.models.user import User
from app.schemas.auth import (
    AuthMeResponse,
    CompanyRegisterRequest,
    LoginRequest,
    RefreshRequest,
    StudentRegisterRequest,
    TokenResponse,
)
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register/student",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(limit_auth_requests)],
    summary="Register a new student account",
)
def register_student(
    payload: StudentRegisterRequest,
    db: Annotated[Session, Depends(get_db)],
) -> TokenResponse:
    return auth_service.register_student(db, payload)


@router.post(
    "/register/company",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(limit_auth_requests)],
    summary="Register a new company account",
)
def register_company(
    payload: CompanyRegisterRequest,
    db: Annotated[Session, Depends(get_db)],
) -> TokenResponse:
    return auth_service.register_company(db, payload)


@router.post(
    "/login",
    response_model=TokenResponse,
    dependencies=[Depends(limit_auth_requests)],
    summary="Authenticate and obtain JWT access & refresh tokens",
)
def login(
    payload: LoginRequest,
    db: Annotated[Session, Depends(get_db)],
) -> TokenResponse:
    return auth_service.login_user(db, payload)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    dependencies=[Depends(limit_auth_requests)],
    summary="Exchange a valid refresh token for a new token pair",
)
def refresh_token(
    payload: RefreshRequest,
    db: Annotated[Session, Depends(get_db)],
) -> TokenResponse:
    return auth_service.refresh_access_token(db, payload.refresh_token)


@router.get(
    "/me",
    response_model=AuthMeResponse,
    summary="Get the currently authenticated user's account summary",
)
def get_me(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> AuthMeResponse:
    return auth_service.get_auth_me(db, current_user)
