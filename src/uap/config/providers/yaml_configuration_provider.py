from pathlib import Path
from typing import Any

import yaml

from uap.config.configuration_provider import ConfigurationProvider
from uap.config.configuration_source import ConfigurationSource


class YamlConfigurationProvider(ConfigurationProvider):
    """Loads configuration from a YAML file."""

    def __init__(self, file_path: str | Path, priority: int = ConfigurationSource.FILE) -> None:
        self._file_path = Path(file_path)
        self._priority = priority
        self._data: dict[str, Any] = {}

    @property
    def priority(self) -> int:
        return self._priority

    def load(self) -> None:
        """Load configuration from a YAML file."""
        with self._file_path.open("r", encoding="utf-8") as file:
            self._data = yaml.safe_load(file) or {}

    def get(self, key: str, default: Any = None) -> Any:
        current: Any = self._data

        for part in key.split("."):
            if not isinstance(current, dict) or part not in current:
                return default
            current = current[part]

        return current

    def has(self, key: str) -> bool:
        return key in self._data

    def keys(self) -> list[str]:
        return list(self._data.keys())
