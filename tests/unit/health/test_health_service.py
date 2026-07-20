from uap.adapter_manager.adapter_manager import DefaultAdapterManager
from uap.contracts.health_reporter import HealthReporter
from uap.health.health_report import SubsystemStatus
from uap.health.health_service import DefaultHealthService
from uap.plugins.plugin_descriptor import ContractConformance, PluginDescriptor, ReadinessStatus
from uap.registry.service_registry import DefaultServiceRegistry


class _AlwaysHealthyService(HealthReporter):
    def check_health(self) -> bool:
        return True


class _AlwaysUnhealthyService(HealthReporter):
    def check_health(self) -> bool:
        return False


def _register_active_adapter(
    manager: DefaultAdapterManager, identity: str = "ui.playwright"
) -> None:
    manager.register(
        PluginDescriptor(
            identity=identity,
            layer="ui",
            contract_conformance=ContractConformance.CONFORMANT,
            readiness_status=ReadinessStatus.LOADED,
        )
    )
    manager.activate(identity)


def test_check_reports_overall_healthy_when_everything_is_fine() -> None:
    service_registry = DefaultServiceRegistry()
    service_registry.register("clock", _AlwaysHealthyService())
    adapter_manager = DefaultAdapterManager()
    _register_active_adapter(adapter_manager)
    health_service = DefaultHealthService(service_registry, adapter_manager)

    report = health_service.check()

    assert report.healthy is True


def test_service_without_health_reporter_defaults_to_healthy() -> None:
    service_registry = DefaultServiceRegistry()
    service_registry.register("plain", object())
    health_service = DefaultHealthService(service_registry, DefaultAdapterManager())

    report = health_service.check()

    assert report.healthy is True
    assert report.subsystems == [SubsystemStatus(name="plain", healthy=True, detail=None)]


def test_unhealthy_service_is_identified_while_others_stay_healthy() -> None:
    service_registry = DefaultServiceRegistry()
    service_registry.register("clock", _AlwaysHealthyService())
    service_registry.register("database", _AlwaysUnhealthyService())
    health_service = DefaultHealthService(service_registry, DefaultAdapterManager())

    report = health_service.check()

    assert report.healthy is False
    by_name = {s.name: s for s in report.subsystems}
    assert by_name["clock"].healthy is True
    assert by_name["database"].healthy is False
    assert by_name["database"].detail == "service reported itself unhealthy"


def test_inactive_adapter_is_reported_unhealthy() -> None:
    adapter_manager = DefaultAdapterManager()
    adapter_manager.register(
        PluginDescriptor(
            identity="ui.playwright",
            layer="ui",
            contract_conformance=ContractConformance.CONFORMANT,
            readiness_status=ReadinessStatus.LOADED,
        )
    )
    health_service = DefaultHealthService(DefaultServiceRegistry(), adapter_manager)

    report = health_service.check()

    assert report.healthy is False
    assert report.subsystems[0].name == "ui.playwright"
    assert report.subsystems[0].healthy is False


def test_failed_adapter_reports_its_failure_reason_as_detail() -> None:
    adapter_manager = DefaultAdapterManager()
    adapter_manager.register(
        PluginDescriptor(
            identity="ui.broken",
            layer="ui",
            contract_conformance=ContractConformance.NON_CONFORMANT,
            readiness_status=ReadinessStatus.FAILED,
            failure_reason="missing required method 'execute'",
        )
    )
    health_service = DefaultHealthService(DefaultServiceRegistry(), adapter_manager)

    report = health_service.check()

    assert report.subsystems[0].detail == "missing required method 'execute'"


def test_empty_registries_report_overall_healthy() -> None:
    health_service = DefaultHealthService(DefaultServiceRegistry(), DefaultAdapterManager())

    report = health_service.check()

    assert report.healthy is True
    assert report.subsystems == []
