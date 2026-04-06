"""Scenario abstraction.

A Scenario is anything that can be `execute()`d once and reports a name.
Different scenario types (search, journey) implement this contract.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class Scenario(ABC):
    @property
    @abstractmethod
    def name(self) -> str: ...

    @abstractmethod
    def execute(self) -> None: ...
