import os
from typing import Any

from uap.config.configuration_provider import ConfigurationProvider
from uap.config.configuration_source import ConfigurationSource


class EnvironmentConfigurationProvider(ConfigurationProvider):
    """Provides configuration from environment variables."""

    def __init__(self, priority: int = ConfigurationSource.ENVIRONMENT) -> None:
        self._priority = priority

    @property
    def priority(self) -> int:
        return self._priority

    def load(self) -> None:
        """Environment variables are available immediately."""

    def get(self, key: str, default: Any = None) -> Any:
        return os.environ.get(key, default)

    def has(self, key: str) -> bool:
        return key in os.environ

    def keys(self) -> list[str]:
        return list(os.environ.keys())
