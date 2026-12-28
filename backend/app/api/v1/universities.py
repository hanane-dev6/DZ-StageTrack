"""Algerian reference data endpoints (universities, specialities, wilayas, study levels)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.speciality import Speciality
from app.models.university import University
from app.schemas.reference import SpecialityOut, UniversityOut, WilayaOut
from app.utils.algeria import ALGERIAN_WILAYAS
from app.utils.enums import STUDY_LEVELS

router = APIRouter(tags=["Reference Data"])


@router.get(
    "/universities",
    response_model=list[UniversityOut],
    summary="List Algerian universities (filterable by wilaya or query)",
)
def list_universities(
    db: Annotated[Session, Depends(get_db)],
    wilaya: str | None = Query(default=None),
    q: str | None = Query(default=None),
) -> list[UniversityOut]:
    stmt = select(University)
    if wilaya and wilaya.strip():
        stmt = stmt.where(University.wilaya.ilike(wilaya.strip()))
    if q and q.strip():
        like = f"%{q.strip()}%"
        stmt = stmt.where(University.nom.ilike(like) | University.sigle.ilike(like))
    universities = db.scalars(stmt.order_by(University.nom.asc())).all()
    return [UniversityOut.model_validate(u) for u in universities]


@router.get(
    "/specialities",
    response_model=list[SpecialityOut],
    summary="List academic specialities",
)
def list_specialities(db: Annotated[Session, Depends(get_db)]) -> list[SpecialityOut]:
    items = db.scalars(select(Speciality).order_by(Speciality.nom.asc())).all()
    return [SpecialityOut.model_validate(s) for s in items]


@router.get(
    "/wilayas",
    response_model=list[WilayaOut],
    summary="List all 58 Algerian wilayas",
)
def list_wilayas() -> list[WilayaOut]:
    return [WilayaOut(**w) for w in ALGERIAN_WILAYAS]


@router.get(
    "/study-levels",
    response_model=list[str],
    summary="List supported Algerian university study levels",
)
def list_study_levels() -> list[str]:
    return STUDY_LEVELS
