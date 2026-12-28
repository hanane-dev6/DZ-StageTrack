"""Student profile service (including non-blocking GitHub sync per uml5.svg)."""

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import ForbiddenException, NotFoundException, UnprocessableException
from app.models.application import Application
from app.models.company import Company
from app.models.offer import Offer
from app.models.speciality import Speciality
from app.models.student import Student
from app.models.university import University
from app.models.user import User
from app.schemas.cv import ExperienceOut, ProjectOut
from app.schemas.github import GithubSyncResultOut
from app.schemas.reference import SkillOut, SpecialityOut, UniversityOut
from app.schemas.student import StudentOut, StudentPublicProfileOut, StudentUpdateRequest
from app.services.cv_service import evaluate_cv_completeness
from app.services.github_service import get_cached_github_status, sync_student_github
from app.utils.enums import UserRole
from app.utils.normalization import is_valid_github_username, normalize_github_username


def build_student_out(
    db: Session, student: Student, github_override: GithubSyncResultOut | None = None
) -> StudentOut:
    github = (
        github_override
        if github_override is not None
        else (get_cached_github_status(db, student.github_username) if student.github_username else None)
    )
    return StudentOut(
        id=student.id,
        user_id=student.user_id,
        email=student.user.email,
        nom=student.nom,
        prenom=student.prenom,
        github_username=student.github_username,
        github=github,
        bio=student.bio,
        wilaya=student.wilaya,
        phone=student.phone,
        university=UniversityOut.model_validate(student.university) if student.university else None,
        speciality=SpecialityOut.model_validate(student.speciality) if student.speciality else None,
        study_level=student.study_level,
        skills=[SkillOut.model_validate(s) for s in student.skills],
        cv_completeness=evaluate_cv_completeness(student),
        created_at=student.created_at,
        updated_at=student.updated_at,
    )


def update_student_profile(
    db: Session, student: Student, payload: StudentUpdateRequest
) -> StudentOut:
    """Update student profile and sync GitHub cache non-blockingly per uml5.svg."""
    if payload.university_id is not None and db.get(University, payload.university_id) is None:
        raise NotFoundException("University not found.", code="UNIVERSITY_NOT_FOUND")
    if payload.speciality_id is not None and db.get(Speciality, payload.speciality_id) is None:
        raise NotFoundException("Speciality not found.", code="SPECIALITY_NOT_FOUND")

    update_data = payload.model_dump(exclude_unset=True, exclude={"github_username"})
    for field, value in update_data.items():
        if isinstance(value, str):
            value = value.strip()
        setattr(student, field, value)

    github_to_sync: str | None = None
    if "github_username" in payload.model_fields_set:
        raw_gh = payload.github_username
        if raw_gh and raw_gh.strip():
            if not is_valid_github_username(raw_gh):
                raise UnprocessableException(
                    "Invalid GitHub username format.", code="INVALID_GITHUB_USERNAME"
                )
            normalized = normalize_github_username(raw_gh)
            student.github_username = normalized
            github_to_sync = normalized
        else:
            student.github_username = None

    db.commit()
    db.refresh(student)

    # Sequence uml5.svg: check 24h cache / call GitHub API / fall back to stale cache.
    # Never block the profile update if GitHub is unavailable.
    github_result: GithubSyncResultOut | None = None
    if github_to_sync:
        github_result = sync_student_github(
            db,
            student,
            username=github_to_sync,
            raise_on_error_without_cache=False,
        )
        db.refresh(student)

    return build_student_out(db, student, github_override=github_result)


def get_student_public_profile(
    db: Session, student_id: int, viewer: User
) -> StudentPublicProfileOut:
    """Return student public profile only to the student themselves or a company they applied to."""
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
        .where(Student.id == student_id)
    )
    student = db.scalar(stmt)
    if student is None:
        raise NotFoundException("Student not found.", code="STUDENT_NOT_FOUND")

    if viewer.role == UserRole.STUDENT.value:
        if student.user_id != viewer.id:
            raise ForbiddenException(
                "You are not allowed to view another student's profile.",
                code="STUDENT_PROFILE_FORBIDDEN",
            )
    elif viewer.role == UserRole.COMPANY.value:
        company = db.scalar(select(Company).where(Company.user_id == viewer.id))
        if company is None:
            raise ForbiddenException("Company profile not found.", code="COMPANY_PROFILE_MISSING")
        has_application = db.scalar(
            select(Application.id)
            .join(Offer, Application.offer_id == Offer.id)
            .where(Application.student_id == student.id, Offer.company_id == company.id)
            .limit(1)
        )
        if has_application is None:
            raise ForbiddenException(
                "Only companies receiving an application from this student can view their profile.",
                code="NO_APPLICATION_ACCESS",
            )
    else:
        raise ForbiddenException("Access forbidden.")

    github = (
        get_cached_github_status(db, student.github_username) if student.github_username else None
    )
    return StudentPublicProfileOut(
        id=student.id,
        nom=student.nom,
        prenom=student.prenom,
        email=student.user.email,
        bio=student.bio,
        wilaya=student.wilaya,
        university=UniversityOut.model_validate(student.university) if student.university else None,
        speciality=SpecialityOut.model_validate(student.speciality) if student.speciality else None,
        study_level=student.study_level,
        github_username=student.github_username,
        github=github,
        skills=[SkillOut.model_validate(s) for s in student.skills],
        projects=[ProjectOut.model_validate(p) for p in student.projects],
        experiences=[ExperienceOut.model_validate(e) for e in student.experiences],
    )
