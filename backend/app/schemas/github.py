"""GitHub synchronization and cache status schemas."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

GithubSource = Literal["live", "cache", "stale_cache", "none"]
GithubSyncState = Literal[
    "SYNCED",
    "CACHED",
    "STALE_CACHE",
    "NOT_FOUND",
    "RATE_LIMITED",
    "UNAVAILABLE",
    "NOT_CONFIGURED",
]


class GithubSyncRequest(BaseModel):
    github_username: str | None = Field(default=None, min_length=1, max_length=100)
    force_refresh: bool = False


class GithubRepoOut(BaseModel):
    name: str
    description: str | None = None
    html_url: str
    language: str | None = None
    stargazers_count: int = 0
    forks_count: int = 0
    updated_at: str | None = None


class GithubProfileDataOut(BaseModel):
    username: str
    name: str | None = None
    bio: str | None = None
    avatar_url: str | None = None
    html_url: str | None = None
    location: str | None = None
    public_repos: int = 0
    followers: int = 0
    following: int = 0
    top_languages: list[str] = Field(default_factory=list)
    repositories: list[dict[str, Any]] = Field(default_factory=list)


class GithubSyncResultOut(BaseModel):
    status: GithubSyncState
    source: GithubSource
    github_username: str | None = None
    is_stale: bool = False
    cached_at: datetime | None = None
    message: str | None = None
    data: dict[str, Any] | None = None
