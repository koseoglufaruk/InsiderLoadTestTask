"""YAML config loader.

Single Responsibility: read YAML files into plain dicts.
Pure I/O - no business logic. Easily mockable in tests.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


class YamlConfigLoader:
    @staticmethod
    def load(path: Path | str) -> dict[str, Any]:
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Config file not found: {path}")
        with path.open("r", encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
        if not isinstance(data, dict):
            raise ValueError(f"Expected mapping at root of {path}, got {type(data)}")
        return data
