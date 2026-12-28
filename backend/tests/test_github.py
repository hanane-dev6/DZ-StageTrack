"""Tests for GitHub synchronization, 24-hour cache, errors, and stale fallback (uml5.svg)."""

from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient
import httpx
from sqlalchemy.orm import Session

from app.models.github_cache import GithubCache
from app.services import github_service
from tests.conftest import register_student_helper

SAMPLE_GH_DATA = {
    "username": "octocat",
    "name": "The Octocat",
    "bio": "GitHub mascot",
    "avatar_url": "https://avatars.githubusercontent.com/u/583231",
    "html_url": "https://github.com/octocat",
    "location": "Algiers",
    "public_repos": 2,
    "followers": 100,
    "following": 5,
    "top_languages": ["Python", "TypeScript"],
    "repositories": [
        {
            "name": "dz-demo",
            "description": "Demo repo",
            "html_url": "https://github.com/octocat/dz-demo",
            "language": "Python",
            "stargazers_count": 10,
            "forks_count": 2,
            "updated_at": "2026-12-01T10:00:00Z",
        }
    ],
}


def test_github_sync_live_and_fresh_cache(
    client: TestClient, ref_data: dict, monkeypatch
):
    student = register_student_helper(client, ref_data)
    calls = {"count": 0}

    def fake_fetch(username: str):
        calls["count"] += 1
        assert username == "octocat"
        return SAMPLE_GH_DATA

    monkeypatch.setattr(github_service, "fetch_github_public_data", fake_fetch)

    # First sync calls GitHub API and saves cache.
    r1 = client.post(
        "/api/v1/github/sync",
        headers=student["headers"],
        json={"github_username": "OctoCat"},
    )
    assert r1.status_code == 200
    assert r1.json()["status"] == "SYNCED"
    assert r1.json()["source"] == "live"
    assert calls["count"] == 1

    # Second sync within 24h returns fresh cache WITHOUT calling GitHub API.
    r2 = client.post("/api/v1/github/sync", headers=student["headers"])
    assert r2.status_code == 200
    assert r2.json()["status"] == "CACHED"
    assert r2.json()["source"] == "cache"
    assert calls["count"] == 1

    # Status endpoint reads cache without calling GitHub API.
    st = client.get("/api/v1/github/status", headers=student["headers"])
    assert st.status_code == 200
    assert st.json()["status"] == "CACHED"
    assert st.json()["data"]["top_languages"] == ["Python", "TypeScript"]


def test_github_expired_cache_refreshes_and_stale_fallback(
    client: TestClient, ref_data: dict, db_session: Session, monkeypatch
):
    student = register_student_helper(client, ref_data)

    # Seed expired cache (30 hours old).
    stale_time = datetime.now(UTC) - timedelta(hours=30)
    db_session.add(
        GithubCache(
            github_username="octocat",
            donnees_json=SAMPLE_GH_DATA,
            updated_at=stale_time,
        )
    )
    db_session.commit()

    # Case 1: GitHub returns 404 -> falls back to stale cache!
    def raise_404(_username: str):
        raise LookupError("GITHUB_NOT_FOUND")

    monkeypatch.setattr(github_service, "fetch_github_public_data", raise_404)
    r_404 = client.post(
        "/api/v1/github/sync",
        headers=student["headers"],
        json={"github_username": "octocat"},
    )
    assert r_404.status_code == 200
    assert r_404.json()["status"] == "STALE_CACHE"
    assert r_404.json()["is_stale"] is True
    assert r_404.json()["data"]["username"] == "octocat"

    # Case 2: GitHub rate limit -> falls back to stale cache!
    def raise_limit(_username: str):
        raise RuntimeError("GITHUB_RATE_LIMITED")

    monkeypatch.setattr(github_service, "fetch_github_public_data", raise_limit)
    r_lim = client.post(
        "/api/v1/github/sync",
        headers=student["headers"],
        json={"github_username": "octocat"},
    )
    assert r_lim.status_code == 200
    assert r_lim.json()["status"] == "STALE_CACHE"

    # Case 3: GitHub recovers -> updates cache to fresh!
    monkeypatch.setattr(github_service, "fetch_github_public_data", lambda _u: SAMPLE_GH_DATA)
    r_ok = client.post(
        "/api/v1/github/sync",
        headers=student["headers"],
        json={"github_username": "octocat"},
    )
    assert r_ok.status_code == 200
    assert r_ok.json()["status"] == "SYNCED"
    assert r_ok.json()["is_stale"] is False


def test_github_errors_without_cache_and_non_blocking_profile_update(
    client: TestClient, ref_data: dict, monkeypatch
):
    student = register_student_helper(client, ref_data)

    # Invalid username rejected.
    bad = client.post(
        "/api/v1/github/sync",
        headers=student["headers"],
        json={"github_username": "bad--user!"},
    )
    assert bad.status_code == 422

    # 404 without cache returns 404.
    monkeypatch.setattr(
        github_service, "fetch_github_public_data", lambda _u: (_ for _ in ()).throw(LookupError())
    )
    r404 = client.post(
        "/api/v1/github/sync",
        headers=student["headers"],
        json={"github_username": "ghostuser"},
    )
    assert r404.status_code == 404

    # Rate limit without cache returns 429.
    monkeypatch.setattr(
        github_service,
        "fetch_github_public_data",
        lambda _u: (_ for _ in ()).throw(RuntimeError("rate limit")),
    )
    r429 = client.post(
        "/api/v1/github/sync",
        headers=student["headers"],
        json={"github_username": "ratelimited"},
    )
    assert r429.status_code == 429

    # Network error during PATCH /students/me does NOT block profile update!
    def raise_timeout(_u: str):
        raise httpx.TimeoutException("timeout")

    monkeypatch.setattr(github_service, "fetch_github_public_data", raise_timeout)
    patch_resp = client.patch(
        "/api/v1/students/me",
        headers=student["headers"],
        json={"github_username": "offlineuser", "bio": "Updated bio works even offline!"},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["bio"] == "Updated bio works even offline!"
    assert patch_resp.json()["github_username"] == "offlineuser"
    assert patch_resp.json()["github"]["status"] == "UNAVAILABLE"
