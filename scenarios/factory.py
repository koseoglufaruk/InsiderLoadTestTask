"""ScenarioFactory - turns YAML scenario definitions into Scenario instances.

Open/Closed: register new scenario types via `register_type` without
modifying existing code.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from core.http_client import HttpClient
from scenarios.base import Scenario
from scenarios.journey_scenario import JourneyScenario
from scenarios.search_scenario import SearchScenario
from scenarios.specs import JourneySpec, SearchSpec
from scenarios.test_data_repository import TestDataRepository

ScenarioBuilder = Callable[[str, dict[str, Any], HttpClient, TestDataRepository], Scenario]


def _build_search(
    name: str,
    spec: dict[str, Any],
    client: HttpClient,
    data: TestDataRepository,
) -> Scenario:
    return SearchScenario(name, SearchSpec.from_dict(spec), client, data)


def _build_journey(
    name: str,
    spec: dict[str, Any],
    client: HttpClient,
    data: TestDataRepository,
) -> Scenario:
    return JourneyScenario(name, JourneySpec.from_dict(spec), client, data)


_BUILDERS: dict[str, ScenarioBuilder] = {
    "search": _build_search,
    "journey": _build_journey,
}


class ScenarioFactory:
    @staticmethod
    def create(
        type_name: str,
        scenario_name: str,
        spec: dict[str, Any],
        client: HttpClient,
        data: TestDataRepository,
    ) -> Scenario:
        if type_name not in _BUILDERS:
            raise KeyError(
                f"Unknown scenario type '{type_name}'. "
                f"Available: {sorted(_BUILDERS)}"
            )
        return _BUILDERS[type_name](scenario_name, spec, client, data)

    @staticmethod
    def register_type(type_name: str, builder: ScenarioBuilder) -> None:
        _BUILDERS[type_name] = builder
