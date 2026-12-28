"""Company profile model (uml2.svg)."""

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.offer import Offer
    from app.models.user import User


class Company(Base, TimestampMixin):
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True
    )
    nom: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    adresse: Mapped[str | None] = mapped_column(String(255), nullable=True)
    wilaya: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    secteur_activite: Mapped[str | None] = mapped_column(String(150), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    recruiter_first_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    recruiter_last_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    professional_email: Mapped[str | None] = mapped_column(String(255), nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="company_profile")
    offers: Mapped[list["Offer"]] = relationship(
        "Offer", back_populates="company", cascade="all, delete-orphan"
    )
