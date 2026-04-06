"""Validation primitives - Strategy pattern foundation."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from core.response import HttpResponse


@dataclass(frozen=True)
class RuleResult:
    passed: bool
    rule_name: str
    message: str = ""

    @classmethod
    def ok(cls, rule_name: str) -> RuleResult:
        return cls(True, rule_name, "")

    @classmethod
    def fail(cls, rule_name: str, message: str) -> RuleResult:
        return cls(False, rule_name, message)


@dataclass(frozen=True)
class ValidationResult:
    passed: bool
    failures: tuple[RuleResult, ...]

    @property
    def first_failure_message(self) -> str:
        return self.failures[0].message if self.failures else ""


class ValidationRule(ABC):
    """A single, composable validation rule (Strategy)."""

    @property
    def name(self) -> str:
        return self.__class__.__name__

    @abstractmethod
    def check(self, response: HttpResponse) -> RuleResult: ...
