from abc import ABC, abstractmethod
from typing import Any


class ConfigurationWriter(ABC):
    """Write configuration contract."""

    @abstractmethod
    def set(self, key: str, value: Any) -> None:
        ...

    @abstractmethod
    def remove(self, key: str) -> None:
        ...

    @abstractmethod
    def clear(self) -> None:
        ...