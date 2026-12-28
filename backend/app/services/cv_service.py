"""Structured CV management, completeness validation, projects, experiences, and skills."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import NotFoundException, UnprocessableException
from app.models.experience import StudentExperience
from app.models.project import StudentProject
from app.models.skill import Skill
from app.models.speciality import Speciality
from app.models.student import Student
from app.models.university import University
from app.schemas.cv import (
    CVCompletenessOut,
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
from app.schemas.reference import SkillOut, SpecialityOut, UniversityOut
from app.services.github_service import get_cached_github_status, sync_student_github
from app.utils.normalization import clean_display_name, is_valid_github_username, normalize_github_username, normalize_skill_name


def evaluate_cv_completeness(student: Student) -> CVCompletenessOut:
    """Validate whether a student's CV is sufficiently complete to apply."""
    settings = get_settings()
    checks: list[tuple[str, bool]] = [
        ("nom", bool(student.nom and student.nom.strip())),
        ("prenom", bool(student.prenom and student.prenom.strip())),
        ("wilaya", bool(student.wilaya and student.wilaya.strip())),
        ("bio", bool(student.bio and len(student.bio.strip()) >= settings.CV_MIN_BIO_LENGTH)),
        ("university_id", student.university_id is not None),
        ("speciality_id", student.speciality_id is not None),
        ("study_level", bool(student.study_level and student.study_level.strip())),
        ("skills", len(student.skills) >= 1),
    ]

    missing = [field for field, ok in checks if not ok]
    completed = len(checks) - len(missing)
    percentage = round((completed * 100) / len(checks))
    is_complete = len(missing) == 0

    if is_complete:
        message = "Your CV is complete and ready to be sent."
    else:
        message = f"Your CV is incomplete. Missing fields: {', '.join(missing)}."

    return CVCompletenessOut(
        is_complete=is_complete,
        completion_percentage=percentage,
        missing_fields=missing,
        message=message,
    )


def build_cv_response(db: Session, student: Student) -> CVOut:
    """Build full structured CV payload including cached GitHub state."""
    github_status = (
        get_cached_github_status(db, student.github_username)
        if student.github_username
        else None
    )
    return CVOut(
        student_id=student.id,
        email=student.user.email,
        nom=student.nom,
        prenom=student.prenom,
        bio=student.bio,
        wilaya=student.wilaya,
        phone=student.phone,
        university=UniversityOut.model_validate(student.university) if student.university else None,
        speciality=SpecialityOut.model_validate(student.speciality) if student.speciality else None,
        study_level=student.study_level,
        github_username=student.github_username,
        github=github_status,
        skills=[SkillOut.model_validate(s) for s in student.skills],
        projects=[ProjectOut.model_validate(p) for p in student.projects],
        experiences=[ExperienceOut.model_validate(e) for e in student.experiences],
        completeness=evaluate_cv_completeness(student),
        updated_at=student.updated_at,
    )


def update_full_cv(db: Session, student: Student, payload: CVUpdateRequest) -> CVOut:
    """Replace/update structured CV sections atomically."""
    if payload.university_id is not None and db.get(University, payload.university_id) is None:
        raise NotFoundException("University not found.", code="UNIVERSITY_NOT_FOUND")
    if payload.speciality_id is not None and db.get(Speciality, payload.speciality_id) is None:
        raise NotFoundException("Speciality not found.", code="SPECIALITY_NOT_FOUND")

    update_fields = payload.model_dump(
        exclude_unset=True, exclude={"skill_ids", "projects", "experiences", "github_username"}
    )
    for field, value in update_fields.items():
        setattr(student, field, value)

    if "skill_ids" in payload.model_fields_set and payload.skill_ids is not None:
        unique_ids = list(dict.fromkeys(payload.skill_ids))
        if unique_ids:
            skills = list(db.scalars(select(Skill).where(Skill.id.in_(unique_ids))).all())
            found_ids = {s.id for s in skills}
            missing_ids = [sid for sid in unique_ids if sid not in found_ids]
            if missing_ids:
                raise NotFoundException(
                    f"Unknown skill IDs: {missing_ids}", code="SKILL_NOT_FOUND"
                )
            student.skills = skills
        else:
            student.skills = []

    if "projects" in payload.model_fields_set and payload.projects is not None:
        student.projects.clear()
        for proj in payload.projects:
            student.projects.append(
                StudentProject(
                    title=proj.title,
                    description=proj.description,
                    technologies=proj.technologies,
                    project_type=proj.project_type,
                    start_date=proj.start_date,
                    end_date=proj.end_date,
                )
            )

    if "experiences" in payload.model_fields_set and payload.experiences is not None:
        student.experiences.clear()
        for exp in payload.experiences:
            student.experiences.append(
                StudentExperience(
                    position=exp.position,
                    organization=exp.organization,
                    description=exp.description,
                    start_date=exp.start_date,
                    end_date=exp.end_date,
                )
            )

    github_changed_to: str | None = None
    if "github_username" in payload.model_fields_set:
        if payload.github_username and payload.github_username.strip():
            if not is_valid_github_username(payload.github_username):
                raise UnprocessableException(
                    "Invalid GitHub username format.", code="INVALID_GITHUB_USERNAME"
                )
            normalized = normalize_github_username(payload.github_username)
            if normalized != student.github_username:
                github_changed_to = normalized
            student.github_username = normalized
        else:
            student.github_username = None

    db.commit()
    db.refresh(student)

    # Non-blocking GitHub cache refresh if username changed.
    if github_changed_to:
        sync_student_github(
            db,
            student,
            username=github_changed_to,
            raise_on_error_without_cache=False,
        )
        db.refresh(student)

    return build_cv_response(db, student)


def add_project(db: Session, student: Student, payload: ProjectCreateRequest) -> StudentProject:
    project = StudentProject(
        student_id=student.id,
        title=payload.title,
        description=payload.description,
        technologies=payload.technologies,
        project_type=payload.project_type,
        start_date=payload.start_date,
        end_date=payload.end_date,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def update_project(
    db: Session, student: Student, project_id: int, payload: ProjectUpdateRequest
) -> StudentProject:
    project = db.scalar(
        select(StudentProject).where(
            StudentProject.id == project_id, StudentProject.student_id == student.id
        )
    )
    if project is None:
        raise NotFoundException("Project not found.", code="PROJECT_NOT_FOUND")

    data = payload.model_dump(exclude_unset=True)
    new_start = data.get("start_date", project.start_date)
    new_end = data.get("end_date", project.end_date)
    if new_start and new_end and new_end < new_start:
        raise UnprocessableException(
            "end_date cannot be earlier than start_date.", code="INVALID_DATE_RANGE"
        )

    for key, value in data.items():
        setattr(project, key, value)
    db.commit()
    db.refresh(project)
    return project


def delete_project(db: Session, student: Student, project_id: int) -> None:
    project = db.scalar(
        select(StudentProject).where(
            StudentProject.id == project_id, StudentProject.student_id == student.id
        )
    )
    if project is None:
        raise NotFoundException("Project not found.", code="PROJECT_NOT_FOUND")
    db.delete(project)
    db.commit()


def add_experience(
    db: Session, student: Student, payload: ExperienceCreateRequest
) -> StudentExperience:
    experience = StudentExperience(
        student_id=student.id,
        position=payload.position,
        organization=payload.organization,
        description=payload.description,
        start_date=payload.start_date,
        end_date=payload.end_date,
    )
    db.add(experience)
    db.commit()
    db.refresh(experience)
    return experience


def update_experience(
    db: Session, student: Student, experience_id: int, payload: ExperienceUpdateRequest
) -> StudentExperience:
    experience = db.scalar(
        select(StudentExperience).where(
            StudentExperience.id == experience_id, StudentExperience.student_id == student.id
        )
    )
    if experience is None:
        raise NotFoundException("Experience not found.", code="EXPERIENCE_NOT_FOUND")

    data = payload.model_dump(exclude_unset=True)
    new_start = data.get("start_date", experience.start_date)
    new_end = data.get("end_date", experience.end_date)
    if new_start and new_end and new_end < new_start:
        raise UnprocessableException(
            "end_date cannot be earlier than start_date.", code="INVALID_DATE_RANGE"
        )

    for key, value in data.items():
        setattr(experience, key, value)
    db.commit()
    db.refresh(experience)
    return experience


def delete_experience(db: Session, student: Student, experience_id: int) -> None:
    experience = db.scalar(
        select(StudentExperience).where(
            StudentExperience.id == experience_id, StudentExperience.student_id == student.id
        )
    )
    if experience is None:
        raise NotFoundException("Experience not found.", code="EXPERIENCE_NOT_FOUND")
    db.delete(experience)
    db.commit()


def add_student_skill(
    db: Session, student: Student, payload: StudentSkillAddRequest
) -> list[Skill]:
    if payload.skill_id is not None:
        skill = db.get(Skill, payload.skill_id)
        if skill is None:
            raise NotFoundException("Skill not found in repository.", code="SKILL_NOT_FOUND")
    else:
        assert payload.nom is not None
        norm = normalize_skill_name(payload.nom)
        skill = db.scalar(select(Skill).where(Skill.normalized_name == norm))
        if skill is None:
            skill = Skill(nom=clean_display_name(payload.nom), normalized_name=norm)
            db.add(skill)
            db.flush()

    existing_ids = {s.id for s in student.skills}
    if skill.id not in existing_ids:
        student.skills.append(skill)
    db.commit()
    db.refresh(student)
    return list(student.skills)


def remove_student_skill(db: Session, student: Student, skill_id: int) -> None:
    target = next((s for s in student.skills if s.id == skill_id), None)
    if target is None:
        raise NotFoundException("Skill not attached to student CV.", code="SKILL_NOT_FOUND")
    student.skills.remove(target)
    db.commit()
