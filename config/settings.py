"""Environment-driven runtime settings.

All values overridable via env vars for CI/CD and multi-environment use.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    base_url: str = field(
        default_factory=lambda: os.getenv("N11_BASE_URL", "https://www.n11.com")
    )
    search_path: str = field(
        default_factory=lambda: os.getenv("N11_SEARCH_PATH", "/arama")
    )
    request_timeout_sec: int = field(
        default_factory=lambda: int(os.getenv("N11_TIMEOUT", "30"))
    )
    max_response_time_ms: int = field(
        default_factory=lambda: int(os.getenv("N11_MAX_RESPONSE_TIME", "5000"))
    )
    min_response_size_bytes: int = field(
        default_factory=lambda: int(os.getenv("N11_MIN_RESPONSE_SIZE", "1000"))
    )
    expected_status_code: int = field(
        default_factory=lambda: int(os.getenv("N11_EXPECTED_STATUS", "200"))
    )
    wait_time_min_sec: float = field(
        default_factory=lambda: float(os.getenv("N11_WAIT_MIN", "1"))
    )
    wait_time_max_sec: float = field(
        default_factory=lambda: float(os.getenv("N11_WAIT_MAX", "3"))
    )
    test_data_path: Path = field(
        default_factory=lambda: Path(
            os.getenv("N11_TEST_DATA", "config/test_data.yaml")
        )
    )
    scenarios_path: Path = field(
        default_factory=lambda: Path(
            os.getenv("N11_SCENARIOS", "config/scenarios.yaml")
        )
    )

    @property
    def default_headers(self) -> dict[str, str]:
        return {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
            "Accept": (
                "text/html,application/xhtml+xml,application/xml;"
                "q=0.9,image/avif,image/webp,*/*;q=0.8"
            ),
            "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
        }


settings = Settings()
