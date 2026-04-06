"""SearchScenario - the single, generic search executor.

Replaces 7 spec-specific scenario classes from the previous design.
Behavior comes from a SearchSpec, not from the class itself.
"""

from __future__ import annotations

import logging
import random

from config.settings import settings
from core.http_client import HttpClient
from core.request_builder import SearchRequestBuilder
from scenarios.base import Scenario
from scenarios.specs import SearchSpec
from scenarios.test_data_repository import TestDataRepository
from validation.chain import ValidationChain
from validation.profiles import ValidationProfileFactory

logger = logging.getLogger(__name__)


class SearchScenario(Scenario):
    def __init__(
        self,
        name: str,
        spec: SearchSpec,
        client: HttpClient,
        data: TestDataRepository,
    ) -> None:
        self._name = name
        self._spec = spec
        self._client = client
        self._data = data
        self._chain: ValidationChain = ValidationProfileFactory.create(
            spec.validation_profile
        )

    @property
    def name(self) -> str:
        return self._name

    def execute(self) -> None:
        request = self._build_request()
        url = f"{settings.base_url}{settings.search_path}?{request.to_query_string()}"
        display_name = request.to_display_name(prefix=f"[{self._name}]")

        try:
            response = self._client.get(url, name=display_name)
        except Exception as exc:
            logger.error("%s: request failed: %s", self._name, exc)
            return

        result = self._chain.validate(response)
        if not result.passed:
            logger.warning(
                "%s: validation failed -> %s",
                self._name,
                "; ".join(f.message for f in result.failures),
            )

    def _build_request(self):
        builder = SearchRequestBuilder().with_query(
            self._data.random_term(self._spec.term_pool)
        )

        if self._spec.sort_pool:
            builder.with_sort(self._data.random_sort(self._spec.sort_pool))

        if self._spec.filter_pool:
            builder.with_filter(self._data.random_filter(self._spec.filter_pool))

        if self._spec.page_range:
            lo, hi = self._spec.page_range
            builder.with_page(random.randint(lo, hi))

        return builder.build()
