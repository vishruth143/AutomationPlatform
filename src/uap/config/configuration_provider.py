from abc import ABC, abstractmethod
from typing import Any


class ConfigurationProvider(ABC):
    """Provides configuration values from a specific source."""

    @abstractmethod
    def load(self) -> None:
        """Load configuration from the underlying source."""
        ...

    @abstractmethod
    def get(self, key: str, default: Any = None) -> Any:
        """Return a configuration value."""
        ...

    @abstractmethod
    def has(self, key: str) -> bool:
        """Return True if the key exists."""
        ...

    @abstractmethod
    def keys(self) -> list[str]:
        """Return all keys known to this provider."""
        ...

    @property
    @abstractmethod
    def priority(self) -> int:
        """Provider priority. Higher values override lower values."""
        ...
