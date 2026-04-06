"""JourneyScenario - composes multiple steps (homepage + searches).

Demonstrates Composite-style use of the same primitives as SearchScenario.
"""

from __future__ import annotations

import logging

from config.settings import settings
from core.http_client import HttpClient
from scenarios.base import Scenario
from scenarios.search_scenario import SearchScenario
from scenarios.specs import JourneySpec
from scenarios.test_data_repository import TestDataRepository
from validation.profiles import ValidationProfileFactory

logger = logging.getLogger(__name__)


class JourneyScenario(Scenario):
    def __init__(
        self,
        name: str,
        spec: JourneySpec,
        client: HttpClient,
        data: TestDataRepository,
    ) -> None:
        self._name = name
        self._spec = spec
        self._client = client
        self._data = data
        self._smoke_chain = ValidationProfileFactory.create("smoke")

    @property
    def name(self) -> str:
        return self._name

    def execute(self) -> None:
        for idx, step in enumerate(self._spec.steps, start=1):
            if step.action == "homepage":
                self._do_homepage(idx)
            elif step.action == "search" and step.search is not None:
                self._do_search(idx, step.search)

    def _do_homepage(self, idx: int) -> None:
        url = f"{settings.base_url}/"
        try:
            response = self._client.get(url, name=f"[{self._name}#{idx}] Homepage")
        except Exception as exc:
            logger.error("%s step %d homepage failed: %s", self._name, idx, exc)
            return
        result = self._smoke_chain.validate(response)
        if not result.passed:
            logger.warning("%s step %d failed: %s", self._name, idx, result.first_failure_message)

    def _do_search(self, idx: int, search_spec) -> None:
        # Reuse SearchScenario for the heavy lifting
        sub = SearchScenario(
            name=f"{self._name}#{idx}",
            spec=search_spec,
            client=self._client,
            data=self._data,
        )
        sub.execute()
