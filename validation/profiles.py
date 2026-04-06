"""Predefined validation profiles - factory for common ValidationChain configurations.

A profile is a named ValidationChain with sensible defaults.
Scenarios reference profiles by string key (loaded from YAML).
"""

from __future__ import annotations

from collections.abc import Callable

from config.settings import settings
from validation.chain import ValidationChain
from validation.rules import (
    ContentContainsAnyRule,
    MaxResponseTimeRule,
    MinSizeRule,
    StatusCodeRule,
)

PRODUCT_MARKERS: tuple[str, ...] = ("product-item", "productItem", "card-body")
EMPTY_RESULT_MARKERS: tuple[str, ...] = ("0 ürün", "noResultHolder", "no-result")


def _has_results_chain() -> ValidationChain:
    return ValidationChain(
        [
            StatusCodeRule(settings.expected_status_code),
            MinSizeRule(settings.min_response_size_bytes),
            MaxResponseTimeRule(settings.max_response_time_ms, hard=False),
            ContentContainsAnyRule(PRODUCT_MARKERS),
        ]
    )


def _no_results_chain() -> ValidationChain:
    return ValidationChain(
        [
            StatusCodeRule(settings.expected_status_code),
            MinSizeRule(settings.min_response_size_bytes),
            ContentContainsAnyRule(EMPTY_RESULT_MARKERS),
        ]
    )


def _smoke_chain() -> ValidationChain:
    """Lightest possible check - status only. Used for homepage etc."""
    return ValidationChain([StatusCodeRule(settings.expected_status_code)])


_PROFILE_REGISTRY: dict[str, Callable[[], ValidationChain]] = {
    "has_results": _has_results_chain,
    "no_results": _no_results_chain,
    "smoke": _smoke_chain,
}


class ValidationProfileFactory:
    @staticmethod
    def create(profile_name: str) -> ValidationChain:
        if profile_name not in _PROFILE_REGISTRY:
            raise KeyError(
                f"Unknown validation profile '{profile_name}'. "
                f"Available: {sorted(_PROFILE_REGISTRY)}"
            )
        return _PROFILE_REGISTRY[profile_name]()

    @staticmethod
    def register(name: str, builder: Callable[[], ValidationChain]) -> None:
        """Extension point - register a new profile without touching this file."""
        _PROFILE_REGISTRY[name] = builder
