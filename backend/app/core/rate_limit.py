"""Lightweight sliding-window rate limiter for sensitive endpoints."""

from collections import defaultdict, deque
import threading
import time

from fastapi import Request, status

from app.core.config import get_settings
from app.core.exceptions import AppException


class SlidingWindowRateLimiter:
    """Thread-safe in-memory per-key sliding window rate limiter."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str, max_requests: int, window_seconds: int = 60) -> None:
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            bucket = self._hits[key]
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if len(bucket) >= max_requests:
                raise AppException(
                    message="Too many requests. Please try again later.",
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    code="RATE_LIMIT_EXCEEDED",
                )
            bucket.append(now)

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


rate_limiter = SlidingWindowRateLimiter()


def _client_key(request: Request, scope: str) -> str:
    forwarded = request.headers.get("X-Forwarded-For")
    client_ip = (
        forwarded.split(",")[0].strip()
        if forwarded
        else (request.client.host if request.client else "unknown")
    )
    return f"{scope}:{client_ip}"


def limit_auth_requests(request: Request) -> None:
    """Rate limit dependency for authentication endpoints."""
    settings = get_settings()
    if settings.RATE_LIMIT_ENABLED:
        rate_limiter.check(
            _client_key(request, "auth"),
            max_requests=settings.RATE_LIMIT_AUTH_PER_MINUTE,
            window_seconds=60,
        )


def limit_github_requests(request: Request) -> None:
    """Rate limit dependency for GitHub synchronization endpoints."""
    settings = get_settings()
    if settings.RATE_LIMIT_ENABLED:
        rate_limiter.check(
            _client_key(request, "github"),
            max_requests=settings.RATE_LIMIT_GITHUB_PER_MINUTE,
            window_seconds=60,
        )
