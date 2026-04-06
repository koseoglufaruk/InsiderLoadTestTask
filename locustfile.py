"""n11.com Search Load Test - Locust entry point.

The locustfile is intentionally tiny: it wires the data-driven framework
into Locust. All test logic lives in:

    config/scenarios.yaml   - what to test
    config/test_data.yaml   - which data to test with
    scenarios/              - how to test (generic primitives)
    validation/             - how to assert
    core/                   - how to talk HTTP

Run:
    python -m locust -H https://www.n11.com                          # Web UI
    python -m locust --headless -u 1 -r 1 --run-time 30s -H https://www.n11.com
"""

from __future__ import annotations

import logging

from locust import User, between, task

from config.settings import settings
from core.http_client import HttpClient
from scenarios.registry import ScenarioRegistry

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-5s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


class N11LoadTestUser(User):
    """Generic load-test user.

    A single @task method dispatches to weighted scenarios loaded from YAML.
    Adding/removing/reordering scenarios does NOT require touching this file.
    """

    wait_time = between(settings.wait_time_min_sec, settings.wait_time_max_sec)

    def on_start(self) -> None:
        self._client = HttpClient()
        self._registry = ScenarioRegistry.from_yaml(
            scenarios_path=settings.scenarios_path,
            test_data_path=settings.test_data_path,
            client=self._client,
        )
        logger.info(
            "User ready with %d scenarios: %s",
            len(self._registry.scenario_names),
            self._registry.scenario_names,
        )

    @task
    def run_scenario(self) -> None:
        scenario = self._registry.pick()
        scenario.execute()
