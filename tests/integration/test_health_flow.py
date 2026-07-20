"""Integration test for User Story 5 (P5): Framework Health Verification.

Validates quickstart.md §5 — an all-healthy report is returned when every
registered service is fine, and a report identifies one specific unhealthy
service while other subsystems remain independently healthy.
"""

from uap.adapter_manager.adapter_manager import DefaultAdapterManager
from uap.contracts.health_reporter import HealthReporter
from uap.health.health_service import DefaultHealthService
from uap.registry.service_registry import DefaultServiceRegistry


class _DatabaseService(HealthReporter):
    def __init__(self) -> None:
        self._healthy = True

    def mark_unavailable(self) -> None:
        self._healthy = False

    def check_health(self) -> bool:
        return self._healthy


def test_health_report_is_healthy_when_all_services_are_fine() -> None:
    service_registry = DefaultServiceRegistry()
    service_registry.register("database", _DatabaseService())
    service_registry.register("clock", object())
    health_service = DefaultHealthService(service_registry, DefaultAdapterManager())

    report = health_service.check()

    assert report.healthy is True


def test_health_report_identifies_one_unhealthy_service_independently() -> None:
    service_registry = DefaultServiceRegistry()
    database = _DatabaseService()
    service_registry.register("database", database)
    service_registry.register("clock", object())
    health_service = DefaultHealthService(service_registry, DefaultAdapterManager())

    database.mark_unavailable()
    report = health_service.check()

    assert report.healthy is False
    by_name = {status.name: status for status in report.subsystems}
    assert by_name["database"].healthy is False
    assert by_name["clock"].healthy is True
