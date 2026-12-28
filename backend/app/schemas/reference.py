"""Schemas for Algerian universities, specialities, wilayas, and normalized skills."""

from pydantic import BaseModel, ConfigDict, Field


class UniversityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nom: str
    sigle: str | None = None
    wilaya: str


class SpecialityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nom: str


class SkillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nom: str
    normalized_name: str


class SkillCreateRequest(BaseModel):
    nom: str = Field(..., min_length=1, max_length=100)


class WilayaOut(BaseModel):
    code: str
    name: str
