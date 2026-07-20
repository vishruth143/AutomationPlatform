from abc import ABC, abstractmethod

from uap.health.health_report import HealthReport


class HealthService(ABC):
    """Reports operational readiness of the Framework Core and each registered
    service/subsystem individually, via pull-based, on-demand aggregation
    (FR-019, FR-020).
    """

    @abstractmethod
    def check(self) -> HealthReport:
        """Aggregate the current health of every registered service and managed
        adapter into a single report."""
        ...
