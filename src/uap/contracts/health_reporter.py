from abc import ABC, abstractmethod


class HealthReporter(ABC):
    """Optional capability a registered service may implement to report its own
    health when asked, rather than being assumed healthy purely by being
    registered (supports FR-019/FR-020's per-subsystem detail)."""

    @abstractmethod
    def check_health(self) -> bool:
        """Return whether this service currently considers itself healthy."""
        ...
