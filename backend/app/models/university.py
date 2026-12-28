"""University reference model."""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class University(Base):
    __tablename__ = "universities"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    nom: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    sigle: Mapped[str | None] = mapped_column(String(50), nullable=True)
    wilaya: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
