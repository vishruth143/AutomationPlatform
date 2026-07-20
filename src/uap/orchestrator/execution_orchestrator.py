from uap.adapter_manager.adapter_manager_exception import UnknownAdapterError
from uap.contracts.adapter_manager import AdapterManager
from uap.contracts.event_bus import EventBus
from uap.contracts.orchestrator import ExecutionOrchestrator as ExecutionOrchestratorPort
from uap.contracts.orchestrator import LayerRunner
from uap.core.lifecycle_hook import LifecycleHook
from uap.events.event import Event
from uap.execution.execution_context import DefaultExecutionContext
from uap.execution.lifecycle_stage import LifecycleStage
from uap.orchestrator.lifecycle_hooks_integration import (
    invoke_execution_hooks,
    invoke_shutdown_hooks,
    invoke_startup_hooks,
)


class DefaultExecutionOrchestrator(ExecutionOrchestratorPort):
    """Coordinates multi-layer execution by invoking each layer's runner through
    the Adapter Manager's activation state, driving the common execution
    lifecycle, invoking lifecycle hooks (FR-035), and isolating failures per
    layer (FR-040).

    Holds no execution state of its own: every outcome is written to the
    per-layer sub-scopes of the `ExecutionContext` passed to `run()`, never
    to instance attributes on the orchestrator.
    """

    def __init__(
        self,
        adapter_manager: AdapterManager,
        event_bus: EventBus,
        hooks: list[LifecycleHook] | None = None,
    ) -> None:
        self._adapter_manager = adapter_manager
        self._event_bus = event_bus
        self._hooks = hooks or []

    def run(
        self,
        context: DefaultExecutionContext,
        layer_runners: dict[str, LayerRunner],
    ) -> None:
        invoke_startup_hooks(self._hooks)
        context.set_lifecycle_stage(LifecycleStage.EXECUTION)
        invoke_execution_hooks(self._hooks)

        for layer, runner in layer_runners.items():
            sub_scope = context.create_sub_scope(layer)

            if not self._is_adapter_active(layer):
                sub_scope.set("error", f"adapter for layer '{layer}' is not active")
                sub_scope.mark_failed()
                self._publish(context, "layer.failed", layer)
                continue

            self._publish(context, "layer.started", layer)

            try:
                runner(sub_scope)
            except Exception as error:  # noqa: BLE001 - deliberate per-layer isolation (FR-040)
                sub_scope.set("error", str(error))
                sub_scope.mark_failed()
                self._publish(context, "layer.failed", layer, error=str(error))
                continue

            sub_scope.mark_succeeded()
            self._publish(context, "layer.succeeded", layer)

        context.set_lifecycle_stage(LifecycleStage.TEARDOWN_REPORTING)
        invoke_shutdown_hooks(self._hooks)

    def _is_adapter_active(self, layer: str) -> bool:
        try:
            return self._adapter_manager.is_active(layer)
        except UnknownAdapterError:
            return False

    def _publish(
        self, context: DefaultExecutionContext, event_type: str, layer: str, **extra: object
    ) -> None:
        self._event_bus.publish(
            Event(
                event_type=event_type,
                payload={"layer": layer, **extra},
                originating_execution=context.execution_id,
            )
        )
