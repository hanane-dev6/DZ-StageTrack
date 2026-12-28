"""University eligibility rules (uml6.svg).

University eligibility is strictly independent from skill matching score.
"""

from app.models.offer import Offer
from app.models.student import Student
from app.schemas.offer import EligibilityResultOut
from app.schemas.reference import UniversityOut


def check_university_eligibility(student: Student, offer: Offer) -> EligibilityResultOut:
    """Evaluate whether a student's university is eligible for an offer."""
    authorized = [UniversityOut.model_validate(u) for u in offer.authorized_universities]

    # CASE 1: No university restriction defined -> all universities are eligible.
    if not authorized:
        return EligibilityResultOut(
            eligible=True,
            reason="Open to all universities",
            is_restricted=False,
            authorized_universities=[],
        )

    authorized_ids = {u.id for u in offer.authorized_universities}

    # CASE 2: Restricted offer -> student must belong to one of the authorized universities.
    if student.university_id is not None and student.university_id in authorized_ids:
        return EligibilityResultOut(
            eligible=True,
            reason="University is authorized",
            is_restricted=True,
            authorized_universities=authorized,
        )

    # CASE 3: Student's university is missing or not in authorized list.
    if student.university_id is None:
        reason = "Your university is not set in your profile, and this offer is restricted to selected universities."
    else:
        allowed_labels = ", ".join(u.sigle or u.nom for u in offer.authorized_universities)
        reason = f"Your university is not authorized for this offer. Restricted to: {allowed_labels}."

    return EligibilityResultOut(
        eligible=False,
        reason=reason,
        is_restricted=True,
        authorized_universities=authorized,
    )
