from abc import ABC, abstractmethod
from typing import Any


class ExecutionContext(ABC):
    """Shared state and identifying metadata for a single, in-progress automation run."""

    @property
    @abstractmethod
    def execution_id(self) -> str:
        """Unique identifier correlating all activity in this run."""
        ...

    @abstractmethod
    def get(self, key: str, default: Any = None) -> Any:
        """Return a value stored in this execution's shared state."""
        ...

    @abstractmethod
    def set(self, key: str, value: Any) -> None:
        """Store a value in this execution's shared state."""
        ...
