"""Scenario specifications - immutable parameter objects parsed from YAML.

These are the contract between YAML config and scenario classes.
Adding a new spec field requires updating only this file and the consumer.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class SearchSpec:
    term_pool: str
    sort_pool: str | None = None
    filter_pool: str | None = None
    page_range: tuple[int, int] | None = None
    validation_profile: str = "has_results"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SearchSpec:
        page_range_raw = data.get("page_range")
        page_range: tuple[int, int] | None = None
        if page_range_raw is not None:
            if not (isinstance(page_range_raw, list) and len(page_range_raw) == 2):
                raise ValueError("page_range must be [min, max]")
            page_range = (int(page_range_raw[0]), int(page_range_raw[1]))

        return cls(
            term_pool=data["term_pool"],
            sort_pool=data.get("sort_pool"),
            filter_pool=data.get("filter_pool"),
            page_range=page_range,
            validation_profile=data.get("validate", "has_results"),
        )


@dataclass(frozen=True)
class JourneyStepSpec:
    action: str  # "homepage" | "search"
    search: SearchSpec | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> JourneyStepSpec:
        action = data["action"]
        if action == "homepage":
            return cls(action="homepage")
        if action == "search":
            return cls(action="search", search=SearchSpec.from_dict(data))
        raise ValueError(f"Unknown journey step action: {action}")


@dataclass(frozen=True)
class JourneySpec:
    steps: tuple[JourneyStepSpec, ...] = field(default_factory=tuple)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> JourneySpec:
        steps_raw = data.get("steps", [])
        return cls(steps=tuple(JourneyStepSpec.from_dict(s) for s in steps_raw))
