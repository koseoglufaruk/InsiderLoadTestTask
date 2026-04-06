"""Fluent request builder for n11 search URLs.

Single Responsibility: turn structured search params into a URL + display name.
No HTTP, no IO - pure data transformation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from urllib.parse import urlencode


@dataclass
class SearchRequest:
    query: str
    sort: str | None = None
    page: int | None = None
    filter_value: str | None = None
    extra_params: dict[str, str] = field(default_factory=dict)

    def to_query_string(self) -> str:
        params: dict[str, str | int] = {"q": self.query}
        if self.sort:
            params["srt"] = self.sort
        if self.page and self.page > 1:
            params["pg"] = self.page
        if self.filter_value:
            params["nbt"] = self.filter_value
        params.update(self.extra_params)
        return urlencode(params)

    def to_display_name(self, prefix: str = "[Search]") -> str:
        parts = [f"{prefix} q={self.query}"]
        if self.sort:
            parts.append(f"srt={self.sort}")
        if self.page and self.page > 1:
            parts.append(f"pg={self.page}")
        if self.filter_value:
            parts.append(f"nbt={self.filter_value}")
        return " | ".join(parts)


class SearchRequestBuilder:
    """Fluent builder - immutable, chainable."""

    def __init__(self) -> None:
        self._req = SearchRequest(query="")

    def with_query(self, term: str) -> SearchRequestBuilder:
        self._req.query = term
        return self

    def with_sort(self, sort: str | None) -> SearchRequestBuilder:
        self._req.sort = sort
        return self

    def with_page(self, page: int | None) -> SearchRequestBuilder:
        self._req.page = page
        return self

    def with_filter(self, filter_value: str | None) -> SearchRequestBuilder:
        self._req.filter_value = filter_value
        return self

    def build(self) -> SearchRequest:
        if not self._req.query:
            raise ValueError("Query term is required")
        return self._req
