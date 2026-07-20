import uuid
from typing import Any

from uap.contracts.execution_context import ExecutionContext as ExecutionContextPort
from uap.execution.execution_exception import UnknownSubScopeError
from uap.execution.execution_sub_scope import ExecutionSubScope
from uap.execution.lifecycle_stage import LifecycleStage


class DefaultExecutionContext(ExecutionContextPort):
    """Shared state and identifying metadata for a single, in-progress automation run.

    Isolated from other concurrently running executions (FR-038); may hold
    nested per-layer sub-scopes for combined multi-layer runs (FR-039).
    """

    def __init__(self, execution_id: str | None = None) -> None:
        self._execution_id = execution_id or str(uuid.uuid4())
        self._lifecycle_stage = LifecycleStage.INITIALIZATION
        self._data: dict[str, Any] = {}
        self._sub_scopes: dict[str, ExecutionSubScope] = {}

    @property
    def execution_id(self) -> str:
        return self._execution_id

    @property
    def lifecycle_stage(self) -> LifecycleStage:
        return self._lifecycle_stage

    def set_lifecycle_stage(self, stage: LifecycleStage) -> None:
        """Advance the execution to a new lifecycle stage."""
        self._lifecycle_stage = stage

    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self._data[key] = value

    def create_sub_scope(self, layer: str) -> ExecutionSubScope:
        """Create (or return the existing) sub-scope for a participating automation layer."""
        if layer not in self._sub_scopes:
            self._sub_scopes[layer] = ExecutionSubScope(layer)
        return self._sub_scopes[layer]

    def get_sub_scope(self, layer: str) -> ExecutionSubScope:
        """Return the sub-scope for a participating automation layer.

        Raises `UnknownSubScopeError` if no sub-scope has been created for that layer.
        """
        if layer not in self._sub_scopes:
            raise UnknownSubScopeError(layer)
        return self._sub_scopes[layer]

    def sub_scopes(self) -> list[ExecutionSubScope]:
        """Return all sub-scopes created so far for this execution."""
        return list(self._sub_scopes.values())
