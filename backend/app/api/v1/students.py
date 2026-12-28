"""Student profile, CV, project, experience, and skill endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_student, get_current_user
from app.models.student import Student
from app.models.user import User
from app.schemas.cv import (
    CVOut,
    CVUpdateRequest,
    ExperienceCreateRequest,
    ExperienceOut,
    ExperienceUpdateRequest,
    ProjectCreateRequest,
    ProjectOut,
    ProjectUpdateRequest,
    StudentSkillAddRequest,
)
from app.schemas.reference import SkillOut
from app.schemas.student import StudentOut, StudentPublicProfileOut, StudentUpdateRequest
from app.services import cv_service, student_service

router = APIRouter(prefix="/students", tags=["Students & CV"])


@router.get("/me", response_model=StudentOut, summary="Get authenticated student profile")
def get_my_profile(
    current_student: Annotated[Student, Depends(get_current_student)],
    db: Annotated[Session, Depends(get_db)],
) -> StudentOut:
    return student_service.build_student_out(db, current_student)


@router.patch(
    "/me",
    response_model=StudentOut,
    summary="Update student profile (triggers non-blocking GitHub sync if username provided)",
)
def update_my_profile(
    payload: StudentUpdateRequest,
    current_student: Annotated[Student, Depends(get_current_student)],
    db: Annotated[Session, Depends(get_db)],
) -> StudentOut:
    return student_service.update_student_profile(db, current_student, payload)


@router.get("/me/cv", response_model=CVOut, summary="Get authenticated student's structured CV")
def get_my_cv(
    current_student: Annotated[Student, Depends(get_current_student)],
    db: Annotated[Session, Depends(get_db)],
) -> CVOut:
    return cv_service.build_cv_response(db, current_student)


@router.put("/me/cv", response_model=CVOut, summary="Update or save full structured CV")
def update_my_cv(
    payload: CVUpdateRequest,
    current_student: Annotated[Student, Depends(get_current_student)],
    db: Annotated[Session, Depends(get_db)],
) -> CVOut:
    return cv_service.update_full_cv(db, current_student, payload)


@router.post(
    "/me/projects",
    response_model=ProjectOut,
    status_code=status.HTTP_201_CREATED,
    summary="Add an academic or personal project to CV",
)
def add_project(
    payload: ProjectCreateRequest,
    current_student: Annotated[Student, Depends(get_current_student)],
    db: Annotated[Session, Depends(get_db)],
) -> ProjectOut:
    project = cv_service.add_project(db, current_student, payload)
    return ProjectOut.model_validate(project)


@router.patch(
    "/me/projects/{project_id}",
    response_model=ProjectOut,
    summary="Update a project on the student's CV",
)
def update_project(
    project_id: int,
    payload: ProjectUpdateRequest,
    current_student: Annotated[Student, Depends(get_current_student)],
    db: Annotated[Session, Depends(get_db)],
) -> ProjectOut:
    project = cv_service.update_project(db, current_student, project_id, payload)
    return ProjectOut.model_validate(project)


@router.delete(
    "/me/projects/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a project from the student's CV",
)
def delete_project(
    project_id: int,
    current_student: Annotated[Student, Depends(get_current_student)],
    db: Annotated[Session, Depends(get_db)],
) -> Response:
    cv_service.delete_project(db, current_student, project_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/me/experiences",
    response_model=ExperienceOut,
    status_code=status.HTTP_201_CREATED,
    summary="Add a professional experience to CV",
)
def add_experience(
    payload: ExperienceCreateRequest,
    current_student: Annotated[Student, Depends(get_current_student)],
    db: Annotated[Session, Depends(get_db)],
) -> ExperienceOut:
    exp = cv_service.add_experience(db, current_student, payload)
    return ExperienceOut.model_validate(exp)


@router.patch(
    "/me/experiences/{experience_id}",
    response_model=ExperienceOut,
    summary="Update an experience on the student's CV",
)
def update_experience(
    experience_id: int,
    payload: ExperienceUpdateRequest,
    current_student: Annotated[Student, Depends(get_current_student)],
    db: Annotated[Session, Depends(get_db)],
) -> ExperienceOut:
    exp = cv_service.update_experience(db, current_student, experience_id, payload)
    return ExperienceOut.model_validate(exp)


@router.delete(
    "/me/experiences/{experience_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an experience from the student's CV",
)
def delete_experience(
    experience_id: int,
    current_student: Annotated[Student, Depends(get_current_student)],
    db: Annotated[Session, Depends(get_db)],
) -> Response:
    cv_service.delete_experience(db, current_student, experience_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/me/skills",
    response_model=list[SkillOut],
    status_code=status.HTTP_201_CREATED,
    summary="Attach a normalized skill to the student's CV",
)
def add_skill(
    payload: StudentSkillAddRequest,
    current_student: Annotated[Student, Depends(get_current_student)],
    db: Annotated[Session, Depends(get_db)],
) -> list[SkillOut]:
    skills = cv_service.add_student_skill(db, current_student, payload)
    return [SkillOut.model_validate(s) for s in skills]


@router.delete(
    "/me/skills/{skill_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove a skill from the student's CV",
)
def remove_skill(
    skill_id: int,
    current_student: Annotated[Student, Depends(get_current_student)],
    db: Annotated[Session, Depends(get_db)],
) -> Response:
    cv_service.remove_student_skill(db, current_student, skill_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/{student_id}/public-profile",
    response_model=StudentPublicProfileOut,
    summary="View student public profile (restricted to owner or companies receiving an application)",
)
def get_student_public_profile(
    student_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> StudentPublicProfileOut:
    return student_service.get_student_public_profile(db, student_id, current_user)
