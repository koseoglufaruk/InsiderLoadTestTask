"""Concrete validation rule strategies.

Each rule has a single responsibility and is independently testable.
Add new rules without touching existing ones (Open/Closed).
"""

from __future__ import annotations

from collections.abc import Iterable

from core.response import HttpResponse
from validation.base import RuleResult, ValidationRule


class StatusCodeRule(ValidationRule):
    def __init__(self, expected: int) -> None:
        self._expected = expected

    def check(self, response: HttpResponse) -> RuleResult:
        if response.status_code == self._expected:
            return RuleResult.ok(self.name)
        return RuleResult.fail(
            self.name,
            f"expected status {self._expected}, got {response.status_code}",
        )


class MinSizeRule(ValidationRule):
    def __init__(self, min_bytes: int) -> None:
        self._min_bytes = min_bytes

    def check(self, response: HttpResponse) -> RuleResult:
        if response.size_bytes >= self._min_bytes:
            return RuleResult.ok(self.name)
        return RuleResult.fail(
            self.name,
            f"body too small: {response.size_bytes} < {self._min_bytes}",
        )


class MaxResponseTimeRule(ValidationRule):
    """Soft check - logs but does not fail by default."""

    def __init__(self, max_ms: int, hard: bool = False) -> None:
        self._max_ms = max_ms
        self._hard = hard

    def check(self, response: HttpResponse) -> RuleResult:
        if response.elapsed_ms <= self._max_ms:
            return RuleResult.ok(self.name)
        msg = f"slow: {response.elapsed_ms:.0f}ms > {self._max_ms}ms"
        if self._hard:
            return RuleResult.fail(self.name, msg)
        return RuleResult.ok(self.name)  # soft - log only


class ContentContainsAnyRule(ValidationRule):
    def __init__(self, markers: Iterable[str]) -> None:
        self._markers = tuple(markers)

    def check(self, response: HttpResponse) -> RuleResult:
        if any(m in response.body for m in self._markers):
            return RuleResult.ok(self.name)
        return RuleResult.fail(
            self.name,
            f"none of {list(self._markers)} found in body",
        )


class ContentContainsAllRule(ValidationRule):
    def __init__(self, markers: Iterable[str]) -> None:
        self._markers = tuple(markers)

    def check(self, response: HttpResponse) -> RuleResult:
        missing = [m for m in self._markers if m not in response.body]
        if not missing:
            return RuleResult.ok(self.name)
        return RuleResult.fail(self.name, f"missing markers: {missing}")


class ContentNotContainsRule(ValidationRule):
    def __init__(self, markers: Iterable[str]) -> None:
        self._markers = tuple(markers)

    def check(self, response: HttpResponse) -> RuleResult:
        found = [m for m in self._markers if m in response.body]
        if not found:
            return RuleResult.ok(self.name)
        return RuleResult.fail(self.name, f"forbidden markers found: {found}")
