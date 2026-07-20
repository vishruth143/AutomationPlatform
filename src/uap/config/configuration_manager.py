from typing import Any

from uap.config.configuration_exception import MissingConfigurationError
from uap.config.configuration_provider import ConfigurationProvider
from uap.contracts.configuration import Configuration


class ConfigurationManager(Configuration):
    """Manages configuration from one or more providers.

    Runtime overrides set via `set()` always take precedence over every
    registered provider, regardless of provider priority.
    """

    def __init__(self) -> None:
        self._providers: list[ConfigurationProvider] = []
        self._overrides: dict[str, Any] = {}

    def add_provider(self, provider: ConfigurationProvider) -> None:
        """Register a configuration provider."""
        provider.load()
        self._providers.append(provider)

    def get(self, key: str, default: Any = None) -> Any:
        """Return the highest-priority value for a configuration key."""
        if key in self._overrides:
            return self._overrides[key]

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
        """Set a runtime override value, taking precedence over all providers."""
        self._overrides[key] = value

    def has(self, key: str) -> bool:
        """Return True if an override or any provider contains the key."""
        if key in self._overrides:
            return True

        return any(provider.has(key) for provider in self._providers)

    def remove(self, key: str) -> None:
        """Remove a runtime override value, if present. Does not affect providers."""
        self._overrides.pop(key, None)

    def clear(self) -> None:
        """Remove all runtime override values. Does not affect providers."""
        self._overrides.clear()

    def keys(self) -> list[str]:
        """Return the union of override keys and every provider's keys."""
        all_keys: set[str] = set(self._overrides.keys())

        for provider in self._providers:
            all_keys.update(provider.keys())

        return sorted(all_keys)

    def validate_required(self, required_keys: list[str]) -> None:
        """Fail fast with a single, clear error if any required key is missing.

        Raises `MissingConfigurationError` listing every missing key at once,
        so callers can report a complete error before automation execution begins.
        """
        missing = [key for key in required_keys if not self.has(key)]

        if missing:
            raise MissingConfigurationError(missing)
