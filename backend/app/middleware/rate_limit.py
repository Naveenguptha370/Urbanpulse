import time
from collections import defaultdict, deque

from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware


class RateLimitMiddleware(BaseHTTPMiddleware):
    """In-memory sliding-window rate limiter per client IP."""

    def __init__(
        self,
        app,
        max_requests: int = 300,
        window_seconds: int = 60,
        trust_proxy_headers: bool = False,
    ) -> None:
        super().__init__(app)
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.trust_proxy_headers = trust_proxy_headers
        self._buckets: dict[str, deque[float]] = defaultdict(deque)

    def _client_key(self, request: Request) -> str:
        if self.trust_proxy_headers:
            forwarded = request.headers.get("X-Forwarded-For")
            if forwarded:
                first_hop = forwarded.split(",", 1)[0].strip()
                if first_hop:
                    return first_hop
        if request.client:
            return request.client.host
        return "unknown"

    def _retry_after(self, bucket: deque[float], now: float) -> int:
        if not bucket:
            return 1
        oldest = bucket[0]
        return max(1, int(round(oldest + self.window_seconds - now)))

    async def dispatch(self, request: Request, call_next):
        if request.url.path in {"/", "/api/v1/health"}:
            return await call_next(request)

        client_key = self._client_key(request)
        now = time.monotonic()
        cutoff = now - self.window_seconds
        bucket = self._buckets[client_key]

        while bucket and bucket[0] < cutoff:
            bucket.popleft()

        if len(bucket) >= self.max_requests:
            retry_after = self._retry_after(bucket, now)
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "error": {
                        "code": "RATE_LIMIT_EXCEEDED",
                        "message": "Too many requests. Please retry shortly.",
                    }
                },
                headers={
                    "Retry-After": str(retry_after),
                    "X-RateLimit-Limit": str(self.max_requests),
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": str(retry_after),
                },
            )

        bucket.append(now)
        response = await call_next(request)
        remaining = max(0, self.max_requests - len(bucket))
        response.headers["X-RateLimit-Limit"] = str(self.max_requests)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        response.headers["X-RateLimit-Window"] = str(self.window_seconds)
        return response
