"""HTTP response value object - decouples scenarios/validators from any HTTP library."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class HttpResponse:
    """Library-agnostic HTTP response.

    Used by validators so they never depend on requests/cloudscraper/locust internals.
    """

    status_code: int
    body: str
    elapsed_ms: float
    size_bytes: int
    url: str
