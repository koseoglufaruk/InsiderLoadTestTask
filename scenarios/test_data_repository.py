"""TestDataRepository - centralized access to YAML test data pools.

Single Responsibility: serve random selections from named pools.
Decouples scenarios from the YAML file format.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from pathlib import Path

from config.loader import YamlConfigLoader


@dataclass(frozen=True)
class TestDataRepository:
    term_pools: dict[str, list[str]]
    sort_pools: dict[str, list[str]]
    filter_pools: dict[str, list[str]]

    @classmethod
    def from_yaml(cls, path: Path | str) -> TestDataRepository:
        data = YamlConfigLoader.load(path)
        return cls(
            term_pools=data.get("term_pools", {}),
            sort_pools=data.get("sort_pools", {}),
            filter_pools=data.get("filter_pools", {}),
        )

    def random_term(self, pool: str) -> str:
        return self._random_from(self.term_pools, pool, "term")

    def random_sort(self, pool: str) -> str:
        return self._random_from(self.sort_pools, pool, "sort")

    def random_filter(self, pool: str) -> str:
        return self._random_from(self.filter_pools, pool, "filter")

    @staticmethod
    def _random_from(
        source: dict[str, list[str]],
        key: str,
        kind: str,
    ) -> str:
        if key not in source:
            raise KeyError(
                f"Unknown {kind} pool '{key}'. Available: {sorted(source)}"
            )
        values = source[key]
        if not values:
            raise ValueError(f"{kind.capitalize()} pool '{key}' is empty")
        return random.choice(values)
