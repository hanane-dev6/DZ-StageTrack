"""ORM models package. Importing this registers all tables on Base.metadata."""

from app.models.application import Application, ApplicationStatusHistory
from app.models.associations import offer_skills, offer_universities, student_skills
from app.models.company import Company
from app.models.experience import StudentExperience
from app.models.github_cache import GithubCache
from app.models.offer import Offer
from app.models.project import StudentProject
from app.models.skill import Skill
from app.models.speciality import Speciality
from app.models.student import Student
from app.models.university import University
from app.models.user import User

__all__ = [
    "Application",
    "ApplicationStatusHistory",
    "Company",
    "GithubCache",
    "Offer",
    "Skill",
    "Speciality",
    "Student",
    "StudentExperience",
    "StudentProject",
    "University",
    "User",
    "offer_skills",
    "offer_universities",
    "student_skills",
]
