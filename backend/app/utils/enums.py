"""Domain enums aligned with DZ-StageTrack UML diagrams."""

from enum import StrEnum


class UserRole(StrEnum):
    STUDENT = "STUDENT"
    COMPANY = "COMPANY"


class OfferStatus(StrEnum):
    DRAFT = "DRAFT"
    PUBLISHED = "PUBLISHED"
    CLOSED = "CLOSED"


class InternshipType(StrEnum):
    STAGE = "STAGE"
    PFE = "PFE"


class ApplicationStatus(StrEnum):
    """Application lifecycle statuses from uml3.svg."""

    RECUE = "RECUE"
    EN_ETUDE = "EN_ETUDE"
    ENTRETIEN = "ENTRETIEN"
    ACCEPTEE = "ACCEPTEE"
    REFUSEE = "REFUSEE"


APPLICATION_STATUS_LABELS: dict[ApplicationStatus, str] = {
    ApplicationStatus.RECUE: "Reçue",
    ApplicationStatus.EN_ETUDE: "En étude",
    ApplicationStatus.ENTRETIEN: "Entretien",
    ApplicationStatus.ACCEPTEE: "Acceptée",
    ApplicationStatus.REFUSEE: "Refusée",
}

# Strict transition table from uml3.svg:
# Note: EN_ETUDE -> REFUSEE is explicitly NOT authorized by the UML specification.
ALLOWED_APPLICATION_TRANSITIONS: dict[ApplicationStatus, tuple[ApplicationStatus, ...]] = {
    ApplicationStatus.RECUE: (ApplicationStatus.EN_ETUDE,),
    ApplicationStatus.EN_ETUDE: (ApplicationStatus.ENTRETIEN,),
    ApplicationStatus.ENTRETIEN: (ApplicationStatus.ACCEPTEE, ApplicationStatus.REFUSEE),
    ApplicationStatus.ACCEPTEE: (),
    ApplicationStatus.REFUSEE: (),
}

TERMINAL_APPLICATION_STATUSES: frozenset[ApplicationStatus] = frozenset(
    {ApplicationStatus.ACCEPTEE, ApplicationStatus.REFUSEE}
)


STUDY_LEVELS: list[str] = [
    "L1",
    "L2",
    "L3",
    "M1",
    "M2",
    "1CP",
    "2CP",
    "1CS",
    "2CS",
    "3CS",
    "Doctorat",
]
