"""ScenarioRegistry - holds loaded scenarios and picks one per task tick.

Implements a weighted random selection so a single Locust @task method
can dispatch to any number of scenarios with relative frequencies.
"""

from __future__ import annotations

import logging
import random
from dataclasses import dataclass
from pathlib import Path

from config.loader import YamlConfigLoader
from core.http_client import HttpClient
from scenarios.base import Scenario
from scenarios.factory import ScenarioFactory
from scenarios.test_data_repository import TestDataRepository

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class WeightedScenario:
    weight: int
    scenario: Scenario


class ScenarioRegistry:
    def __init__(self, items: list[WeightedScenario]) -> None:
        if not items:
            raise ValueError("ScenarioRegistry cannot be empty")
        self._items = items
        self._weights = [i.weight for i in items]
        self._scenarios = [i.scenario for i in items]

    @classmethod
    def from_yaml(
        cls,
        scenarios_path: Path | str,
        test_data_path: Path | str,
        client: HttpClient,
    ) -> ScenarioRegistry:
        data = YamlConfigLoader.load(scenarios_path)
        repo = TestDataRepository.from_yaml(test_data_path)

        items: list[WeightedScenario] = []
        for entry in data.get("scenarios", []):
            scenario = ScenarioFactory.create(
                type_name=entry["type"],
                scenario_name=entry["name"],
                spec=entry.get("spec", {}),
                client=client,
                data=repo,
            )
            items.append(
                WeightedScenario(
                    weight=int(entry.get("weight", 1)),
                    scenario=scenario,
                )
            )

        logger.info("Loaded %d scenarios from %s", len(items), scenarios_path)
        return cls(items)

    def pick(self) -> Scenario:
        return random.choices(self._scenarios, weights=self._weights, k=1)[0]

    @property
    def scenario_names(self) -> list[str]:
        return [s.name for s in self._scenarios]
