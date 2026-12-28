"""GitHub API 24-hour cache model (uml2.svg / uml5.svg)."""

from datetime import datetime
from typing import Any

from sqlalchemy import JSON, DateTime, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, utc_now

PortableJSON = JSON().with_variant(JSONB(), "postgresql")


class GithubCache(Base):
    __tablename__ = "github_cache"

    github_username: Mapped[str] = mapped_column(String(100), primary_key=True)
    donnees_json: Mapped[dict[str, Any]] = mapped_column(PortableJSON, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
        index=True,
    )
