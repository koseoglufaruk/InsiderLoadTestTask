"""Generic HTTP client with Cloudflare bypass + Locust event reporting.

Single Responsibility: execute HTTP requests, fire Locust metrics, return HttpResponse.
No knowledge of search/n11 specifics - reusable for any endpoint on any host.
"""

from __future__ import annotations

import time
from typing import Any

import cloudscraper
from locust import events

from config.settings import settings
from core.response import HttpResponse


class HttpClient:
    """Generic HTTP client.

    - Backed by cloudscraper for Cloudflare WAF bypass.
    - Fires `locust.events.request` for every call so the built-in Locust
      stats UI / CSV / HTML reporters work without any custom code.
    - Returns library-agnostic HttpResponse so callers stay decoupled.
    """

    def __init__(self) -> None:
        self._session: Any = cloudscraper.create_scraper()
        self._session.headers.update(settings.default_headers)

    def get(self, url: str, *, name: str) -> HttpResponse:
        return self._request("GET", url, name=name)

    def request(self, method: str, url: str, *, name: str, **kwargs: Any) -> HttpResponse:
        return self._request(method, url, name=name, **kwargs)

    def _request(
        self,
        method: str,
        url: str,
        *,
        name: str,
        **kwargs: Any,
    ) -> HttpResponse:
        start = time.perf_counter()
        exc: Exception | None = None
        status = 0
        body = ""
        size = 0
        try:
            resp = self._session.request(
                method,
                url,
                timeout=settings.request_timeout_sec,
                **kwargs,
            )
            status = resp.status_code
            body = resp.text
            size = len(resp.content)
        except Exception as e:
            exc = e
        finally:
            elapsed_ms = (time.perf_counter() - start) * 1000
            events.request.fire(
                request_type=method,
                name=name,
                response_time=elapsed_ms,
                response_length=size,
                exception=exc,
                context={},
            )

        if exc is not None:
            raise exc

        return HttpResponse(
            status_code=status,
            body=body,
            elapsed_ms=elapsed_ms,
            size_bytes=size,
            url=url,
        )
