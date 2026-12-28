"""Normalization and validation helpers for skills, emails, and GitHub handles."""

import re

_MULTI_SPACE_RE = re.compile(r"\s+")
_GITHUB_USERNAME_RE = re.compile(r"^[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,37}[a-zA-Z0-9])?$")


def normalize_skill_name(name: str) -> str:
    """Normalize a skill name for case-insensitive, whitespace-safe matching."""
    cleaned = _MULTI_SPACE_RE.sub(" ", name.strip())
    return cleaned.lower()


def clean_display_name(name: str) -> str:
    """Collapse redundant whitespace while preserving casing."""
    return _MULTI_SPACE_RE.sub(" ", name.strip())


def normalize_github_username(username: str) -> str:
    """Normalize a GitHub username to lowercase trimmed form."""
    return username.strip().lstrip("@").lower()


def is_valid_github_username(username: str) -> bool:
    """Validate against GitHub username syntax rules (1-39 chars, no double hyphens)."""
    cleaned = normalize_github_username(username)
    if not cleaned or "--" in cleaned:
        return False
    return bool(_GITHUB_USERNAME_RE.match(cleaned))
