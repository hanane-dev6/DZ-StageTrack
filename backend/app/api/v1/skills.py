"""Centralized technical skill repository endpoints (/api/v1/skills/*)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.skill import Skill
from app.models.user import User
from app.schemas.reference import SkillCreateRequest, SkillOut
from app.utils.normalization import clean_display_name, normalize_skill_name

router = APIRouter(prefix="/skills", tags=["Skills"])


@router.get("", response_model=list[SkillOut], summary="List all skills in the repository")
def list_skills(db: Annotated[Session, Depends(get_db)]) -> list[SkillOut]:
    skills = db.scalars(select(Skill).order_by(Skill.nom.asc())).all()
    return [SkillOut.model_validate(s) for s in skills]


@router.get(
    "/search",
    response_model=list[SkillOut],
    summary="Search normalized skills by keyword",
)
def search_skills(
    db: Annotated[Session, Depends(get_db)],
    q: str = Query(..., min_length=1, max_length=100),
    limit: int = Query(default=20, ge=1, le=100),
) -> list[SkillOut]:
    norm = normalize_skill_name(q)
    skills = db.scalars(
        select(Skill)
        .where(Skill.normalized_name.ilike(f"%{norm}%"))
        .order_by(Skill.nom.asc())
        .limit(limit)
    ).all()
    return [SkillOut.model_validate(s) for s in skills]


@router.post(
    "",
    response_model=SkillOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create a normalized skill if it does not already exist (idempotent)",
)
def create_skill(
    payload: SkillCreateRequest,
    _user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SkillOut:
    norm = normalize_skill_name(payload.nom)
    existing = db.scalar(select(Skill).where(Skill.normalized_name == norm))
    if existing is not None:
        return SkillOut.model_validate(existing)

    skill = Skill(nom=clean_display_name(payload.nom), normalized_name=norm)
    db.add(skill)
    db.commit()
    db.refresh(skill)
    return SkillOut.model_validate(skill)
