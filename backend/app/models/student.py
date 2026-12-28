"""Student profile model (uml2.svg)."""

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, TimestampMixin
from app.models.associations import student_skills

if TYPE_CHECKING:
    from app.models.application import Application
    from app.models.experience import StudentExperience
    from app.models.project import StudentProject
    from app.models.skill import Skill
    from app.models.speciality import Speciality
    from app.models.university import University
    from app.models.user import User


class Student(Base, TimestampMixin):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True
    )
    nom: Mapped[str] = mapped_column(String(120), nullable=False)
    prenom: Mapped[str] = mapped_column(String(120), nullable=False)
    github_username: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)
    wilaya: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    university_id: Mapped[int | None] = mapped_column(
        ForeignKey("universities.id", ondelete="SET NULL"), nullable=True, index=True
    )
    speciality_id: Mapped[int | None] = mapped_column(
        ForeignKey("specialities.id", ondelete="SET NULL"), nullable=True, index=True
    )
    study_level: Mapped[str | None] = mapped_column(String(40), nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="student_profile")
    university: Mapped["University | None"] = relationship("University")
    speciality: Mapped["Speciality | None"] = relationship("Speciality")
    skills: Mapped[list["Skill"]] = relationship(
        "Skill", secondary=student_skills, lazy="selectin"
    )
    projects: Mapped[list["StudentProject"]] = relationship(
        "StudentProject",
        back_populates="student",
        cascade="all, delete-orphan",
        order_by="StudentProject.id.desc()",
        lazy="selectin",
    )
    experiences: Mapped[list["StudentExperience"]] = relationship(
        "StudentExperience",
        back_populates="student",
        cascade="all, delete-orphan",
        order_by="StudentExperience.id.desc()",
        lazy="selectin",
    )
    applications: Mapped[list["Application"]] = relationship(
        "Application", back_populates="student", cascade="all, delete-orphan"
    )
