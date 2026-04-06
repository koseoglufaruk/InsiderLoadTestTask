"""ValidationChain - composes multiple ValidationRule strategies."""

from __future__ import annotations

from collections.abc import Iterable

from core.response import HttpResponse
from validation.base import RuleResult, ValidationResult, ValidationRule


class ValidationChain:
    """Executes a sequence of ValidationRule strategies against a response."""

    def __init__(self, rules: Iterable[ValidationRule]) -> None:
        self._rules: tuple[ValidationRule, ...] = tuple(rules)
        if not self._rules:
            raise ValueError("ValidationChain requires at least one rule")

    def validate(self, response: HttpResponse) -> ValidationResult:
        failures: list[RuleResult] = []
        for rule in self._rules:
            result = rule.check(response)
            if not result.passed:
                failures.append(result)
        return ValidationResult(
            passed=not failures,
            failures=tuple(failures),
        )

    def __len__(self) -> int:
        return len(self._rules)
