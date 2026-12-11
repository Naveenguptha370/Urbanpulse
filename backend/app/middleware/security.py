"""Security headers and lightweight rate-limiting middleware."""

import time
from collections import defaultdict

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Attach standard HTTP security headers to every response."""

    async def dispatch(self, request: Request, call_next) -> Response:
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Simple per-IP sliding-window rate limiter (120 req/min)."""

    def __init__(
        self,
        app,
        max_requests: int = 120,
        window_seconds: int = 60,
        trust_proxy_headers: bool = False,
    ) -> None:
        super().__init__(app)
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.trust_proxy_headers = trust_proxy_headers
        self._hits: dict[str, list[float]] = defaultdict(list)

    def _client_key(self, request: Request) -> str:
        """Resolve a stable client key, optionally honoring a trusted proxy header."""
        if self.trust_proxy_headers:
            forwarded_for = request.headers.get("X-Forwarded-For")
            if forwarded_for:
                first_hop = forwarded_for.split(",", 1)[0].strip()
                if first_hop:
                    return first_hop
        if request.client:
            return request.client.host
        return "local"

    async def dispatch(self, request: Request, call_next) -> Response:
        client_key = self._client_key(request)
        now = time.monotonic()
        cutoff = now - self.window_seconds
        recent = [timestamp for timestamp in self._hits[client_key] if timestamp > cutoff]
        if len(recent) >= self.max_requests:
            retry_after = max(1, int(round(recent[0] + self.window_seconds - now)))
            return Response(
                content='{"detail":"Rate limit exceeded. Try again shortly."}',
                status_code=429,
                media_type="application/json",
                headers={
                    "Retry-After": str(retry_after),
                    "X-RateLimit-Limit": str(self.max_requests),
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": str(retry_after),
                },
            )
        recent.append(now)
        self._hits[client_key] = recent
        response = await call_next(request)
        remaining = max(0, self.max_requests - len(recent))
        response.headers["X-RateLimit-Limit"] = str(self.max_requests)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        response.headers["X-RateLimit-Window"] = str(self.window_seconds)
        return response
