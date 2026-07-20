from uap.contracts.adapter_manager import AdapterManager
from uap.contracts.health_reporter import HealthReporter
from uap.contracts.health_service import HealthService as HealthServicePort
from uap.contracts.service_registry import ServiceRegistry
from uap.health.health_report import HealthReport, SubsystemStatus


class DefaultHealthService(HealthServicePort):
    """Pull-based health aggregator over the Service Registry and Adapter
    Manager, reporting per-subsystem status without mutating either module.

    A registered service is considered healthy by default; if it implements
    `HealthReporter`, its own `check_health()` result is used instead. A
    managed adapter is considered healthy when it is active (i.e., it was
    successfully activated, proving it loaded and passed readiness
    validation); an inactive adapter is reported unhealthy with its
    descriptor's failure reason, if any.
    """

    def __init__(self, service_registry: ServiceRegistry, adapter_manager: AdapterManager) -> None:
        self._service_registry = service_registry
        self._adapter_manager = adapter_manager

    def check(self) -> HealthReport:
        subsystems = [*self._service_statuses(), *self._adapter_statuses()]
        overall_healthy = all(subsystem.healthy for subsystem in subsystems)
        return HealthReport(healthy=overall_healthy, subsystems=subsystems)

    def _service_statuses(self) -> list[SubsystemStatus]:
        statuses = []
        for identity in self._service_registry.identities():
            service = self._service_registry.resolve(identity)
            if isinstance(service, HealthReporter):
                healthy = service.check_health()
                detail = None if healthy else "service reported itself unhealthy"
            else:
                healthy = True
                detail = None
            statuses.append(SubsystemStatus(name=identity, healthy=healthy, detail=detail))
        return statuses

    def _adapter_statuses(self) -> list[SubsystemStatus]:
        statuses = []
        for status in self._adapter_manager.statuses():
            healthy = status.active
            detail = None if healthy else status.descriptor.failure_reason
            statuses.append(
                SubsystemStatus(name=status.descriptor.identity, healthy=healthy, detail=detail)
            )
        return statuses
