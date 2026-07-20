"""Integration test for User Story 4 (P4): Execution Context & Event Bus.

Validates quickstart.md §4 — concurrent executions are fully isolated from
one another, a combined multi-layer execution isolates a failing layer
without aborting the others, and the event bus tolerates publishing with
no subscribers.
"""

import threading

from uap.adapter_manager.adapter_manager import DefaultAdapterManager
from uap.events.event import Event
from uap.events.event_bus import InProcessEventBus
from uap.execution.current import bind_execution, current_execution
from uap.execution.execution_context import DefaultExecutionContext
from uap.execution.execution_sub_scope import ExecutionSubScope
from uap.execution.failure_state import FailureState
from uap.orchestrator.execution_orchestrator import DefaultExecutionOrchestrator
from uap.plugins.plugin_descriptor import ContractConformance, PluginDescriptor, ReadinessStatus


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


def test_concurrent_executions_are_isolated_from_one_another() -> None:
    seen_ids: list[str] = []

    def _run(execution_id: str) -> None:
        with bind_execution(DefaultExecutionContext(execution_id)):
            seen_ids.append(current_execution().execution_id)

    threads = [threading.Thread(target=_run, args=(f"exec-{i}",)) for i in range(3)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert sorted(seen_ids) == ["exec-0", "exec-1", "exec-2"]


def test_combined_execution_isolates_a_failing_layer_and_delivers_events() -> None:
    adapter_manager = _active_adapter_manager("ui", "api")
    event_bus = InProcessEventBus()
    received: list[Event] = []
    event_bus.subscribe("layer.failed", received.append)
    event_bus.subscribe("layer.succeeded", received.append)
    orchestrator = DefaultExecutionOrchestrator(adapter_manager, event_bus)
    context = DefaultExecutionContext()

    def _ui_runner(scope: ExecutionSubScope) -> None:
        raise RuntimeError("ui crashed")

    def _api_runner(scope: ExecutionSubScope) -> None:
        scope.set("done", True)

    orchestrator.run(context, {"ui": _ui_runner, "api": _api_runner})

    assert context.get_sub_scope("ui").failure_state == FailureState.FAILED
    assert context.get_sub_scope("api").failure_state == FailureState.SUCCEEDED
    assert {event.event_type for event in received} == {"layer.failed", "layer.succeeded"}


def test_event_bus_tolerates_publishing_with_no_subscribers() -> None:
    event_bus = InProcessEventBus()

    event_bus.publish(Event(event_type="no.subscribers.here", payload=None))
