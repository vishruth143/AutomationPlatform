from abc import ABC, abstractmethod

from uap.adapter_manager.adapter_status import AdapterStatus
from uap.plugins.plugin_descriptor import PluginDescriptor


class AdapterManager(ABC):
    """Owns the runtime lifecycle of discovered adapters: activation/deactivation,
    readiness validation, and status reporting (FR-007–009, FR-027–029, FR-042).

    Coordinates with Plugin Discovery so discovery stays focused purely on
    finding and validating contract conformance, while the Adapter Manager
    owns what happens to an adapter after it is discovered.
    """

    @abstractmethod
    def register(self, descriptor: PluginDescriptor) -> None:
        """Begin managing a discovered plugin/adapter descriptor.

        Must reject a second registration under an identity that is already
        managed rather than silently replacing it.
        """
        ...

    @abstractmethod
    def activate(self, identity: str) -> None:
        """Activate a managed adapter.

        Must refuse to activate an adapter that failed to load (readiness).
        """
        ...

    @abstractmethod
    def deactivate(self, identity: str) -> None:
        """Deactivate a managed adapter."""
        ...

    @abstractmethod
    def is_active(self, identity: str) -> bool:
        """Return True if the managed adapter is currently active."""
        ...

    @abstractmethod
    def status(self, identity: str) -> AdapterStatus:
        """Return the current status of a managed adapter."""
        ...

    @abstractmethod
    def statuses(self) -> list[AdapterStatus]:
        """Return the current status of every managed adapter."""
        ...
