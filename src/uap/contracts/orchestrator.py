from abc import ABC, abstractmethod
from collections.abc import Callable

from uap.execution.execution_context import DefaultExecutionContext
from uap.execution.execution_sub_scope import ExecutionSubScope

LayerRunner = Callable[[ExecutionSubScope], None]


class ExecutionOrchestrator(ABC):
    """Coordinates multi-layer execution: invokes adapters (via the Adapter
    Manager) in the required order, drives the common execution lifecycle,
    and isolates failures per layer — while delegating all state storage to
    the Execution Context rather than holding state itself (FR-031, FR-033,
    FR-039, FR-040).
    """

    @abstractmethod
    def run(
        self,
        context: DefaultExecutionContext,
        layer_runners: dict[str, LayerRunner],
    ) -> None:
        """Run each layer in `layer_runners`, in the given order, within `context`.

        Each layer gets its own sub-scope of `context`. A failure in one
        layer's runner (or an inactive adapter for that layer) is recorded on
        that layer's sub-scope and does not prevent the remaining layers from
        running (FR-040).
        """
        ...
