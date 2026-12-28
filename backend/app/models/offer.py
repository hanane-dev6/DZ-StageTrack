"""Internship offer model (uml2.svg)."""

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, TimestampMixin
from app.models.associations import offer_skills, offer_universities
from app.utils.enums import InternshipType, OfferStatus

if TYPE_CHECKING:
    from app.models.application import Application
    from app.models.company import Company
    from app.models.skill import Skill
    from app.models.university import University


class Offer(Base, TimestampMixin):
    __tablename__ = "offers"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    company_id: Mapped[int] = mapped_column(
        ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    titre: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    missions: Mapped[str | None] = mapped_column(Text, nullable=True)
    lieu: Mapped[str] = mapped_column(String(255), nullable=False)
    wilaya: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    duree: Mapped[str] = mapped_column(String(100), nullable=False)
    date_limite: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    type_stage: Mapped[str] = mapped_column(
        String(30), default=InternshipType.STAGE.value, nullable=False, index=True
    )
    statut: Mapped[str] = mapped_column(
        String(20), default=OfferStatus.PUBLISHED.value, nullable=False, index=True
    )

    company: Mapped["Company"] = relationship("Company", back_populates="offers")
    required_skills: Mapped[list["Skill"]] = relationship(
        "Skill", secondary=offer_skills, lazy="selectin"
    )
    authorized_universities: Mapped[list["University"]] = relationship(
        "University", secondary=offer_universities, lazy="selectin"
    )
    applications: Mapped[list["Application"]] = relationship(
        "Application", back_populates="offer", cascade="all, delete-orphan"
    )
