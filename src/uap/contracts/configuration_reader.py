from abc import ABC, abstractmethod
from typing import Any


class ConfigurationReader(ABC):
    """Read-only configuration contract."""

    @abstractmethod
    def get(self, key: str, default: Any = None) -> Any:
        ...

    @abstractmethod
    def has(self, key: str) -> bool:
        ...

    @abstractmethod
    def keys(self) -> list[str]:
        ...