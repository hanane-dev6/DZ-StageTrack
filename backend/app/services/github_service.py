"""GitHub REST API synchronization with 24-hour PostgreSQL cache (uml5.svg)."""

from collections import Counter
from datetime import UTC, datetime, timedelta
import logging
import ssl
from typing import Any

import httpx
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import utc_now
from app.core.exceptions import ExternalServiceException, NotFoundException, UnprocessableException
from app.models.github_cache import GithubCache
from app.models.student import Student
from app.schemas.github import GithubSyncResultOut
from app.utils.normalization import is_valid_github_username, normalize_github_username

logger = logging.getLogger("dz_stagetrack.github")


def _ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def _is_cache_fresh(cache: GithubCache) -> bool:
    settings = get_settings()
    ttl = timedelta(hours=settings.GITHUB_CACHE_TTL_HOURS)
    return (utc_now() - _ensure_utc(cache.updated_at)) < ttl


def _build_headers() -> dict[str, str]:
    settings = get_settings()
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "DZ-StageTrack-Backend/1.0",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if settings.GITHUB_API_TOKEN:
        headers["Authorization"] = f"Bearer {settings.GITHUB_API_TOKEN}"
    return headers


def _build_ssl_context() -> ssl.SSLContext:
    """Use the OS default trust store for TLS verification (supports Windows & Linux)."""
    ctx = ssl.create_default_context()
    ctx.load_default_certs()
    return ctx


def fetch_github_public_data(username: str) -> dict[str, Any]:
    """Fetch public GitHub profile, repositories, and aggregated languages."""
    settings = get_settings()
    base = settings.GITHUB_API_BASE_URL.rstrip("/")
    headers = _build_headers()
    ssl_ctx = _build_ssl_context()

    with httpx.Client(
        timeout=settings.GITHUB_TIMEOUT_SECONDS, headers=headers, verify=ssl_ctx
    ) as client:
        profile_resp = client.get(f"{base}/users/{username}")
        if profile_resp.status_code == 404:
            raise LookupError("GITHUB_NOT_FOUND")
        if profile_resp.status_code in (403, 429):
            raise RuntimeError("GITHUB_RATE_LIMITED")
        profile_resp.raise_for_status()
        profile = profile_resp.json()

        repos_resp = client.get(
            f"{base}/users/{username}/repos",
            params={"sort": "updated", "per_page": settings.GITHUB_MAX_REPOS, "type": "owner"},
        )
        if repos_resp.status_code in (403, 429):
            raise RuntimeError("GITHUB_RATE_LIMITED")
        repos_resp.raise_for_status()
        repos_raw = repos_resp.json()

        # Filter defensively to public repositories only.
        public_repos = [r for r in repos_raw if not r.get("private", False)]

        language_weights: Counter[str] = Counter()
        for repo in public_repos:
            lang = repo.get("language")
            if lang:
                language_weights[lang] += 1

        # Optionally enrich with per-repo /languages bytes for top repos.
        for repo in public_repos[: settings.GITHUB_LANGUAGE_REPOS_LIMIT]:
            repo_name = repo.get("name")
            if not repo_name:
                continue
            try:
                lang_resp = client.get(f"{base}/repos/{username}/{repo_name}/languages")
                if lang_resp.status_code == 200:
                    for lang_name, byte_count in lang_resp.json().items():
                        if isinstance(byte_count, int) and byte_count > 0:
                            language_weights[lang_name] += 1
            except httpx.HTTPError:
                # Language enrichment is best-effort and non-blocking.
                continue

        formatted_repos = [
            {
                "name": repo.get("name"),
                "description": repo.get("description"),
                "html_url": repo.get("html_url"),
                "language": repo.get("language"),
                "stargazers_count": repo.get("stargazers_count", 0),
                "forks_count": repo.get("forks_count", 0),
                "updated_at": repo.get("updated_at"),
            }
            for repo in public_repos
        ]

        return {
            "username": profile.get("login", username),
            "name": profile.get("name"),
            "bio": profile.get("bio"),
            "avatar_url": profile.get("avatar_url"),
            "html_url": profile.get("html_url"),
            "location": profile.get("location"),
            "public_repos": profile.get("public_repos", len(formatted_repos)),
            "followers": profile.get("followers", 0),
            "following": profile.get("following", 0),
            "top_languages": [lang for lang, _ in language_weights.most_common(10)],
            "repositories": formatted_repos,
        }


def get_cached_github_status(db: Session, username: str | None) -> GithubSyncResultOut:
    """Read local cache state without contacting GitHub."""
    if not username:
        return GithubSyncResultOut(
            status="NOT_CONFIGURED",
            source="none",
            github_username=None,
            is_stale=False,
            message="No GitHub username configured.",
            data=None,
        )

    normalized = normalize_github_username(username)
    cache = db.get(GithubCache, normalized)
    if cache is None:
        return GithubSyncResultOut(
            status="UNAVAILABLE",
            source="none",
            github_username=normalized,
            is_stale=False,
            message="GitHub profile has not been synchronized yet.",
            data=None,
        )

    fresh = _is_cache_fresh(cache)
    return GithubSyncResultOut(
        status="CACHED" if fresh else "STALE_CACHE",
        source="cache" if fresh else "stale_cache",
        github_username=normalized,
        is_stale=not fresh,
        cached_at=_ensure_utc(cache.updated_at),
        message="Cached GitHub data is fresh." if fresh else "Cached GitHub data is older than 24 hours.",
        data=cache.donnees_json,
    )


def sync_student_github(
    db: Session,
    student: Student,
    username: str | None = None,
    *,
    force_refresh: bool = False,
    raise_on_error_without_cache: bool = True,
) -> GithubSyncResultOut:
    """Synchronize a student's public GitHub profile following uml5.svg.

    1. Validate username.
    2. Check local cache (< 24h old unless force_refresh).
    3. Fetch public profile + repos + languages from GitHub API.
    4. Save to PostgreSQL github_cache and update student.github_username.
    5. On error (404, rate limit, timeout, downtime), fall back to stale cache.
    """
    raw_username = username if username is not None else student.github_username
    if not raw_username or not raw_username.strip():
        raise UnprocessableException(
            "Please provide a GitHub username to synchronize.",
            code="GITHUB_USERNAME_REQUIRED",
        )

    if not is_valid_github_username(raw_username):
        if raise_on_error_without_cache:
            raise UnprocessableException(
                "Invalid GitHub username format.",
                code="INVALID_GITHUB_USERNAME",
            )
        return GithubSyncResultOut(
            status="UNAVAILABLE",
            source="none",
            github_username=raw_username.strip(),
            message="Invalid GitHub username format.",
            data=None,
        )

    normalized = normalize_github_username(raw_username)
    cache = db.get(GithubCache, normalized)

    if cache is not None and not force_refresh and _is_cache_fresh(cache):
        if student.github_username != normalized:
            student.github_username = normalized
            db.commit()
        return GithubSyncResultOut(
            status="CACHED",
            source="cache",
            github_username=normalized,
            is_stale=False,
            cached_at=_ensure_utc(cache.updated_at),
            message="Returned fresh cached GitHub data (less than 24 hours old).",
            data=cache.donnees_json,
        )

    try:
        data = fetch_github_public_data(normalized)
    except LookupError:
        logger.info("GitHub user not found: %s", normalized)
        if cache is not None:
            return GithubSyncResultOut(
                status="STALE_CACHE",
                source="stale_cache",
                github_username=normalized,
                is_stale=True,
                cached_at=_ensure_utc(cache.updated_at),
                message="GitHub user returned 404. Returned stale cached data.",
                data=cache.donnees_json,
            )
        if raise_on_error_without_cache:
            raise NotFoundException(
                f"GitHub user '{normalized}' was not found.",
                code="GITHUB_USER_NOT_FOUND",
            )
        return GithubSyncResultOut(
            status="NOT_FOUND",
            source="none",
            github_username=normalized,
            message=f"GitHub user '{normalized}' was not found.",
            data=None,
        )
    except RuntimeError:
        logger.warning("GitHub API rate limit reached for user: %s", normalized)
        if cache is not None:
            return GithubSyncResultOut(
                status="STALE_CACHE",
                source="stale_cache",
                github_username=normalized,
                is_stale=True,
                cached_at=_ensure_utc(cache.updated_at),
                message="GitHub API rate limit reached. Returned stale cached data.",
                data=cache.donnees_json,
            )
        if raise_on_error_without_cache:
            raise ExternalServiceException(
                "GitHub API rate limit reached. Please try again later.",
                status_code=429,
                code="GITHUB_RATE_LIMITED",
            )
        return GithubSyncResultOut(
            status="RATE_LIMITED",
            source="none",
            github_username=normalized,
            message="GitHub API rate limit reached. Please try again later.",
            data=None,
        )
    except (httpx.TimeoutException, httpx.HTTPError) as exc:
        logger.warning("GitHub API error for %s: %s", normalized, exc)
        if cache is not None:
            return GithubSyncResultOut(
                status="STALE_CACHE",
                source="stale_cache",
                github_username=normalized,
                is_stale=True,
                cached_at=_ensure_utc(cache.updated_at),
                message="GitHub API unavailable. Returned stale cached data.",
                data=cache.donnees_json,
            )
        if raise_on_error_without_cache:
            raise ExternalServiceException(
                "GitHub API is currently unavailable.",
                status_code=502,
                code="GITHUB_UNAVAILABLE",
            )
        return GithubSyncResultOut(
            status="UNAVAILABLE",
            source="none",
            github_username=normalized,
            message="GitHub API is currently unavailable.",
            data=None,
        )

    now = utc_now()
    if cache is None:
        cache = GithubCache(github_username=normalized, donnees_json=data, updated_at=now)
        db.add(cache)
    else:
        cache.donnees_json = data
        cache.updated_at = now

    student.github_username = normalized
    db.commit()
    db.refresh(cache)

    return GithubSyncResultOut(
        status="SYNCED",
        source="live",
        github_username=normalized,
        is_stale=False,
        cached_at=_ensure_utc(cache.updated_at),
        message="GitHub profile synchronized successfully.",
        data=cache.donnees_json,
    )
