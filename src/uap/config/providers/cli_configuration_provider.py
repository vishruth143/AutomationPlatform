from typing import Any

from uap.config.configuration_provider import ConfigurationProvider
from uap.config.configuration_source import ConfigurationSource


class CliConfigurationProvider(ConfigurationProvider):
    """Provides configuration from command-line arguments."""

    def __init__(
        self,
        arguments: dict[str, Any],
        priority: int = ConfigurationSource.COMMAND_LINE,
    ) -> None:
        self._arguments = arguments
        self._priority = priority

    @property
    def priority(self) -> int:
        return self._priority

    def load(self) -> None:
        """Arguments are already available."""

    def get(self, key: str, default: Any = None) -> Any:
        return self._arguments.get(key, default)

    def has(self, key: str) -> bool:
        return key in self._arguments

    def keys(self) -> list[str]:
        return list(self._arguments.keys())
