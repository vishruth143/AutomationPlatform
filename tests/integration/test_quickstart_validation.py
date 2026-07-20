"""Scripted, end-to-end validation of every quickstart.md scenario (T070).

Composes real (non-mocked) Framework Core components into one coherent
walkthrough mirroring quickstart.md's five numbered validation scenarios,
plus its capability-discovery cross-cutting check. Each numbered section
below corresponds directly to a quickstart.md section of the same number.
"""

import pytest

from uap.adapter_manager.adapter_manager import DefaultAdapterManager
from uap.adapter_manager.discovery_integration import register_discovered_adapters
from uap.config.configuration_exception import MissingConfigurationError
from uap.config.configuration_manager import ConfigurationManager
from uap.config.configuration_source import ConfigurationSource
from uap.config.providers.dictionary_configuration_provider import (
    DictionaryConfigurationProvider,
)
from uap.contracts.health_reporter import HealthReporter
from uap.di.dependency_container import DefaultDependencyContainer
from uap.events.event import Event
from uap.events.event_bus import InProcessEventBus
from uap.execution.correlated_logging import get_correlated_logger
from uap.execution.current import bind_execution
from uap.execution.execution_context import DefaultExecutionContext
from uap.execution.execution_sub_scope import ExecutionSubScope
from uap.execution.failure_state import FailureState
from uap.health.health_service import DefaultHealthService
from uap.logging.logger import DefaultLogger
from uap.metadata.capability_registry import DefaultCapabilityRegistry
from uap.metadata.framework_metadata import DefaultFrameworkMetadata
from uap.orchestrator.execution_orchestrator import DefaultExecutionOrchestrator
from uap.plugins.plugin_descriptor import ContractConformance, PluginDescriptor, ReadinessStatus
from uap.plugins.plugin_discovery import PluginDiscovery
from uap.registry.registry_exception import (
    DuplicateServiceRegistrationError,
    ServiceNotRegisteredError,
)
from uap.registry.service_registry import DefaultServiceRegistry


class _ClockService(HealthReporter):
    def __init__(self) -> None:
        self._healthy = True

    def mark_unavailable(self) -> None:
        self._healthy = False

    def check_health(self) -> bool:
        return self._healthy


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


def test_quickstart_scenarios_end_to_end() -> None:
    # --- 1. Configuration & Logging (US1) ---
    config = ConfigurationManager()
    config.add_provider(
        DictionaryConfigurationProvider({"base_url": "http://file-value"}, ConfigurationSource.FILE)
    )
    config.add_provider(
        DictionaryConfigurationProvider(
            {"base_url": "http://env-value", "api_key": "secret"},
            ConfigurationSource.ENVIRONMENT,
        )
    )
    assert config.get("base_url") == "http://env-value"

    with pytest.raises(MissingConfigurationError):
        config.validate_required(["base_url", "api_key", "missing_key"])
    config.validate_required(["base_url", "api_key"])  # does not raise

    records = []
    ui_logger = DefaultLogger("ui", sink=records.append)
    api_logger = DefaultLogger("api", sink=records.append)
    context = DefaultExecutionContext()

    with bind_execution(context):
        get_correlated_logger(ui_logger).info("layer started")
        get_correlated_logger(api_logger).info("layer started")

    assert {record.fields["correlation_id"] for record in records} == {context.execution_id}

    # --- 2. Plugin & Adapter Discovery (US2) ---
    discovery = PluginDiscovery()
    descriptors = discovery.discover(
        ["integration_fixture_plugins:ValidUiPlugin", "integration_fixture_plugins:NotAPlugin"]
    )
    discovery_adapter_manager = DefaultAdapterManager()
    register_discovered_adapters(discovery_adapter_manager, descriptors)

    assert discovery_adapter_manager.is_active("ui.sample") is True
    failed_descriptor = next(d for d in descriptors if d.readiness_status is ReadinessStatus.FAILED)
    assert discovery_adapter_manager.is_active(failed_descriptor.identity) is False

    # --- 3. Dependency Injection & Service Registry (US3) ---
    di_container = DefaultDependencyContainer()
    service_registry = DefaultServiceRegistry()
    clock = _ClockService()
    di_container.register("clock", lambda: clock, singleton=True)
    service_registry.register("clock", di_container.resolve("clock"))

    assert service_registry.resolve("clock") is clock
    with pytest.raises(DuplicateServiceRegistrationError):
        service_registry.register("clock", _ClockService())
    with pytest.raises(ServiceNotRegisteredError):
        service_registry.resolve("unknown")

    # --- 4. Execution Context & Event Bus (US4) ---
    other_context = DefaultExecutionContext()
    assert other_context.execution_id != context.execution_id

    event_bus = InProcessEventBus()
    received: list[Event] = []
    event_bus.subscribe("layer.failed", received.append)
    event_bus.subscribe("layer.succeeded", received.append)
    orchestration_adapter_manager = _active_adapter_manager("ui", "api")
    orchestrator = DefaultExecutionOrchestrator(orchestration_adapter_manager, event_bus)

    def _ui_runner(scope: ExecutionSubScope) -> None:
        raise RuntimeError("ui crashed")

    def _api_runner(scope: ExecutionSubScope) -> None:
        scope.set("done", True)

    orchestrator.run(context, {"ui": _ui_runner, "api": _api_runner})

    assert context.get_sub_scope("ui").failure_state == FailureState.FAILED
    assert context.get_sub_scope("api").failure_state == FailureState.SUCCEEDED
    assert {event.event_type for event in received} == {"layer.failed", "layer.succeeded"}

    event_bus.publish(Event(event_type="no.subscribers.here", payload=None))  # must not raise

    # --- 5. Health Check (US5) ---
    health_service = DefaultHealthService(service_registry, orchestration_adapter_manager)
    assert health_service.check().healthy is True

    clock.mark_unavailable()
    degraded_report = health_service.check()
    assert degraded_report.healthy is False
    by_name = {status.name: status for status in degraded_report.subsystems}
    assert by_name["clock"].healthy is False
    assert by_name["ui"].healthy is True
    assert by_name["api"].healthy is True

    # --- Cross-cutting: Capability discovery (FR-036, FR-037) ---
    capability_registry = DefaultCapabilityRegistry(orchestration_adapter_manager, service_registry)
    framework_metadata = DefaultFrameworkMetadata("1.0.0", capability_registry)

    assert set(framework_metadata.supported_layers()) == {"ui", "api"}
    assert "clock" in framework_metadata.registered_services()
    assert framework_metadata.version() == "1.0.0"
