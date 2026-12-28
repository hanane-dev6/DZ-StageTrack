"""Skill matching engine (uml6.svg).

Formula:
    MATCHING SCORE = (NUMBER OF COMMON SKILLS / NUMBER OF REQUIRED SKILLS) * 100
"""

from collections.abc import Iterable

from app.models.offer import Offer
from app.models.skill import Skill
from app.models.student import Student
from app.schemas.offer import MatchingResultOut
from app.utils.normalization import normalize_skill_name


def compute_skill_matching(
    student_skills: Iterable[Skill],
    required_skills: Iterable[Skill],
) -> MatchingResultOut:
    """Compute case-insensitive, deduplicated normalized skill intersection."""
    student_norm_set: set[str] = set()
    for skill in student_skills:
        norm = skill.normalized_name or normalize_skill_name(skill.nom)
        if norm:
            student_norm_set.add(norm)

    # Deduplicate required skills while preserving first display order.
    required_by_norm: dict[str, str] = {}
    for skill in required_skills:
        norm = skill.normalized_name or normalize_skill_name(skill.nom)
        if norm and norm not in required_by_norm:
            required_by_norm[norm] = skill.nom

    total_required = len(required_by_norm)
    if total_required == 0:
        # Documented safe handling: zero required skills avoids division by zero.
        return MatchingResultOut(
            score=0.0,
            common_skills=[],
            missing_skills=[],
            total_required=0,
            total_matched=0,
        )

    common_skills: list[str] = []
    missing_skills: list[str] = []
    for norm, display_name in required_by_norm.items():
        if norm in student_norm_set:
            common_skills.append(display_name)
        else:
            missing_skills.append(display_name)

    total_matched = len(common_skills)
    # Use integer numerator scaling before division for deterministic rounding.
    score = round((total_matched * 100) / total_required, 2)

    return MatchingResultOut(
        score=score,
        common_skills=common_skills,
        missing_skills=missing_skills,
        total_required=total_required,
        total_matched=total_matched,
    )


def compute_offer_matching(student: Student, offer: Offer) -> MatchingResultOut:
    """Compute matching result between a Student and an Offer."""
    return compute_skill_matching(student.skills, offer.required_skills)
