from typing import Any

from uap.config.configuration_provider import ConfigurationProvider


class DictionaryConfigurationProvider(ConfigurationProvider):
    """Configuration provider backed by a Python dictionary."""

    def __init__(
        self,
        data: dict[str, Any],
        priority: int = 0,
    ) -> None:
        self._data = data
        self._priority = priority

    @property
    def priority(self) -> int:
        return self._priority

    def load(self) -> None:
        """Nothing to load for in-memory configuration."""

    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    def has(self, key: str) -> bool:
        return key in self._data