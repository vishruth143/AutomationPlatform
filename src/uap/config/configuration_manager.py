from typing import Any

from uap.config.configuration_provider import ConfigurationProvider
from uap.contracts.configuration import Configuration


class ConfigurationManager(Configuration):
    """Manages configuration from one or more providers."""

    def __init__(self) -> None:
        self._providers: list[ConfigurationProvider] = []

    def add_provider(self, provider: ConfigurationProvider) -> None:
        """Register a configuration provider."""
        self._providers.append(provider)

    def get(self, key: str, default: Any = None) -> Any:
        """Return the highest-priority value for a configuration key."""
        providers = sorted(
            self._providers,
            key=lambda provider: provider.priority,
            reverse=True,
        )

        for provider in providers:
            if provider.has(key):
                return provider.get(key)

        return default

    def set(self, key: str, value: Any) -> None:
        raise NotImplementedError

    def has(self, key: str) -> bool:
        """Return True if any provider contains the key."""
        return any(provider.has(key) for provider in self._providers)

    def remove(self, key: str) -> None:
        raise NotImplementedError

    def clear(self) -> None:
        raise NotImplementedError

    def keys(self) -> list[str]:
        raise NotImplementedError