"""GitHub synchronization endpoints (/api/v1/github/*)."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_student
from app.core.rate_limit import limit_github_requests
from app.models.student import Student
from app.schemas.github import GithubSyncRequest, GithubSyncResultOut
from app.services import github_service

router = APIRouter(prefix="/github", tags=["GitHub Integration"])


@router.post(
    "/sync",
    response_model=GithubSyncResultOut,
    dependencies=[Depends(limit_github_requests)],
    summary="Synchronize student's public GitHub profile using 24-hour cache (uml5.svg)",
)
def sync_github(
    current_student: Annotated[Student, Depends(get_current_student)],
    db: Annotated[Session, Depends(get_db)],
    payload: GithubSyncRequest | None = None,
) -> GithubSyncResultOut:
    req = payload or GithubSyncRequest()
    return github_service.sync_student_github(
        db,
        current_student,
        username=req.github_username,
        force_refresh=req.force_refresh,
        raise_on_error_without_cache=True,
    )


@router.get(
    "/status",
    response_model=GithubSyncResultOut,
    summary="Get cached GitHub synchronization status without contacting GitHub",
)
def github_status(
    current_student: Annotated[Student, Depends(get_current_student)],
    db: Annotated[Session, Depends(get_db)],
) -> GithubSyncResultOut:
    return github_service.get_cached_github_status(db, current_student.github_username)
