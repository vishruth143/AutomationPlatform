from uap.adapter_manager.adapter_manager import DefaultAdapterManager
from uap.core.lifecycle_hook import LifecycleHook
from uap.events.event import Event
from uap.events.event_bus import InProcessEventBus
from uap.execution.execution_context import DefaultExecutionContext
from uap.execution.execution_sub_scope import ExecutionSubScope
from uap.execution.failure_state import FailureState
from uap.execution.lifecycle_stage import LifecycleStage
from uap.orchestrator.execution_orchestrator import DefaultExecutionOrchestrator
from uap.plugins.plugin_descriptor import ContractConformance, PluginDescriptor, ReadinessStatus


class _RecordingHook(LifecycleHook):
    def __init__(self) -> None:
        self.calls: list[str] = []

    def on_startup(self) -> None:
        self.calls.append("startup")

    def on_execution(self) -> None:
        self.calls.append("execution")

    def on_shutdown(self) -> None:
        self.calls.append("shutdown")


def _active_adapter_manager(*layers: str) -> DefaultAdapterManager:
    manager = DefaultAdapterManager()
    for layer in layers:
        manager.register(
            PluginDescriptor(
                identity=layer,
                layer=layer,
                contract_conformance=ContractConformance.CONFORMANT,
                readiness_status=ReadinessStatus.LOADED,
            )
        )
        manager.activate(layer)
    return manager


def test_run_marks_sub_scope_succeeded_when_runner_completes() -> None:
    adapter_manager = _active_adapter_manager("ui")
    orchestrator = DefaultExecutionOrchestrator(adapter_manager, InProcessEventBus())
    context = DefaultExecutionContext()

    orchestrator.run(context, {"ui": lambda scope: scope.set("done", True)})

    ui_scope = context.get_sub_scope("ui")
    assert ui_scope.failure_state == FailureState.SUCCEEDED
    assert ui_scope.get("done") is True


def test_run_sets_lifecycle_stage_to_teardown_reporting_when_done() -> None:
    adapter_manager = _active_adapter_manager("ui")
    orchestrator = DefaultExecutionOrchestrator(adapter_manager, InProcessEventBus())
    context = DefaultExecutionContext()

    orchestrator.run(context, {"ui": lambda scope: None})

    assert context.lifecycle_stage == LifecycleStage.TEARDOWN_REPORTING


def test_run_isolates_a_failing_layer_from_the_rest() -> None:
    adapter_manager = _active_adapter_manager("ui", "api")
    orchestrator = DefaultExecutionOrchestrator(adapter_manager, InProcessEventBus())
    context = DefaultExecutionContext()

    def _boom(scope: ExecutionSubScope) -> None:
        raise ValueError("layer exploded")

    orchestrator.run(context, {"ui": _boom, "api": lambda scope: scope.set("done", True)})

    assert context.get_sub_scope("ui").failure_state == FailureState.FAILED
    assert context.get_sub_scope("ui").get("error") == "layer exploded"
    assert context.get_sub_scope("api").failure_state == FailureState.SUCCEEDED


def test_run_marks_failed_when_adapter_is_not_active() -> None:
    adapter_manager = DefaultAdapterManager()
    adapter_manager.register(
        PluginDescriptor(
            identity="ui",
            layer="ui",
            contract_conformance=ContractConformance.CONFORMANT,
            readiness_status=ReadinessStatus.LOADED,
        )
    )
    orchestrator = DefaultExecutionOrchestrator(adapter_manager, InProcessEventBus())
    context = DefaultExecutionContext()
    invoked = False

    def _runner(scope: ExecutionSubScope) -> None:
        nonlocal invoked
        invoked = True

    orchestrator.run(context, {"ui": _runner})

    assert invoked is False
    assert context.get_sub_scope("ui").failure_state == FailureState.FAILED


def test_run_marks_failed_when_adapter_is_unregistered() -> None:
    orchestrator = DefaultExecutionOrchestrator(DefaultAdapterManager(), InProcessEventBus())
    context = DefaultExecutionContext()

    orchestrator.run(context, {"ui": lambda scope: None})

    assert context.get_sub_scope("ui").failure_state == FailureState.FAILED


def test_run_publishes_lifecycle_events_for_each_layer() -> None:
    adapter_manager = _active_adapter_manager("ui")
    event_bus = InProcessEventBus()
    received: list[Event] = []
    event_bus.subscribe("layer.started", received.append)
    event_bus.subscribe("layer.succeeded", received.append)
    orchestrator = DefaultExecutionOrchestrator(adapter_manager, event_bus)
    context = DefaultExecutionContext()

    orchestrator.run(context, {"ui": lambda scope: None})

    event_types = [event.event_type for event in received]
    assert event_types == ["layer.started", "layer.succeeded"]
    assert received[0].originating_execution == context.execution_id


def test_run_publishes_failed_event_with_error_payload() -> None:
    adapter_manager = _active_adapter_manager("ui")
    event_bus = InProcessEventBus()
    received: list[Event] = []
    event_bus.subscribe("layer.failed", received.append)
    orchestrator = DefaultExecutionOrchestrator(adapter_manager, event_bus)
    context = DefaultExecutionContext()

    def _boom(scope: ExecutionSubScope) -> None:
        raise ValueError("layer exploded")

    orchestrator.run(context, {"ui": _boom})

    assert len(received) == 1
    assert received[0].payload["error"] == "layer exploded"


def test_run_invokes_lifecycle_hooks_in_order() -> None:
    adapter_manager = _active_adapter_manager("ui")
    hook = _RecordingHook()
    orchestrator = DefaultExecutionOrchestrator(adapter_manager, InProcessEventBus(), hooks=[hook])
    context = DefaultExecutionContext()

    orchestrator.run(context, {"ui": lambda scope: None})

    assert hook.calls == ["startup", "execution", "shutdown"]


def test_run_preserves_layer_ordering() -> None:
    adapter_manager = _active_adapter_manager("first", "second", "third")
    orchestrator = DefaultExecutionOrchestrator(adapter_manager, InProcessEventBus())
    context = DefaultExecutionContext()
    order: list[str] = []

    orchestrator.run(
        context,
        {
            "first": lambda scope: order.append("first"),
            "second": lambda scope: order.append("second"),
            "third": lambda scope: order.append("third"),
        },
    )

    assert order == ["first", "second", "third"]
