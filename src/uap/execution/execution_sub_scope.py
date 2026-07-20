from typing import Any

from uap.execution.failure_state import FailureState


class ExecutionSubScope:
    """State scoped to one automation layer within a combined multi-layer execution.

    Nested inside a parent `ExecutionContext` (FR-039); tracks its own failure
    state independently of sibling sub-scopes (FR-040).
    """

    def __init__(self, layer: str) -> None:
        self._layer = layer
        self._data: dict[str, Any] = {}
        self._failure_state = FailureState.PENDING

    @property
    def layer(self) -> str:
        return self._layer

    @property
    def failure_state(self) -> FailureState:
        return self._failure_state

    def mark_succeeded(self) -> None:
        """Record that this layer's portion of the execution succeeded."""
        self._failure_state = FailureState.SUCCEEDED

    def mark_failed(self) -> None:
        """Record that this layer's portion of the execution failed."""
        self._failure_state = FailureState.FAILED

    def get(self, key: str, default: Any = None) -> Any:
        """Return a value stored in this sub-scope's state."""
        return self._data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Store a value in this sub-scope's state."""
        self._data[key] = value
