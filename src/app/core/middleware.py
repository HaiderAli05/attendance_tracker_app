"""Pure ASGI middleware: security headers, rate limit, body size limit."""
import time
from collections import deque

from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import PlainTextResponse


class SecurityHeaders:
    HEADERS = {
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "Referrer-Policy": "no-referrer",
        "Cache-Control": "no-store",
    }

    # def __init__(self, app, docs_enabled: bool = False):
    #     self.app, self.docs_enabled = app, docs_enabled

    def __init__(self, app, docs_paths: tuple[str, ...] = ()):
        self.app, self.docs_paths = app, docs_paths

    async def __call__(self, scope, receive, send):
        async def add_headers(message):
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                headers.update(self.HEADERS)
                # if not (self.docs_enabled and scope["path"].startswith("/docs")):
                if not scope["path"].startswith(self.docs_paths):
                    headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
            await send(message)

        await self.app(scope, receive, add_headers if scope["type"] == "http" else send)


class RateLimit:
    """Sliding window per client IP, in memory. Use Redis when you run several workers."""

    def __init__(self, app, api_per_minute: int, device_per_minute: int):
        self.app = app
        self.limits = {"api": api_per_minute, "device": device_per_minute}
        self.hits: dict[tuple[str, str], deque[float]] = {}

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        kind = "device" if scope["path"].startswith("/iclock") else "api"
        ip = scope["client"][0] if scope.get("client") else "unknown"
        now = time.monotonic()
        if len(self.hits) > 10_000:  # bound memory
            self.hits = {k: v for k, v in self.hits.items() if v and now - v[-1] < 60}
        window = self.hits.setdefault((kind, ip), deque())
        while window and now - window[0] >= 60:
            window.popleft()
        if len(window) >= self.limits[kind]:
            response = PlainTextResponse("Too many requests", 429, {"Retry-After": "60"})
            return await response(scope, receive, send)
        window.append(now)
        await self.app(scope, receive, send)


class BodyLimit:
    def __init__(self, app, max_bytes: int):
        self.app, self.max_bytes = app, max_bytes

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        too_big = PlainTextResponse("Payload too large", 413)
        declared = Headers(scope=scope).get("content-length", "0")
        if declared.isdigit() and int(declared) > self.max_bytes:
            return await too_big(scope, receive, send)
        # Also count real bytes: the header can be missing or lie.
        body, more = bytearray(), True
        while more:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            body += message.get("body", b"")
            more = message.get("more_body", False)
            if len(body) > self.max_bytes:
                return await too_big(scope, receive, send)
        sent = False

        async def replay():
            nonlocal sent
            if sent:
                return await receive()
            sent = True
            return {"type": "http.request", "body": bytes(body), "more_body": False}

        await self.app(scope, replay, send)