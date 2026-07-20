from abc import ABC, abstractmethod

from uap.plugins.plugin_descriptor import PluginDescriptor


class CapabilityRegistry(ABC):
    """Exposes, read-only, what the framework currently has available:
    registered adapters/plugins, supported automation layers, supported
    execution modes, and registered shared services (FR-036).
    """

    @abstractmethod
    def registered_adapters(self) -> list[PluginDescriptor]:
        """Return the descriptor of every adapter currently managed by the Adapter Manager."""
        ...

    @abstractmethod
    def supported_layers(self) -> list[str]:
        """Return the distinct automation layers served by registered adapters."""
        ...

    @abstractmethod
    def supported_execution_modes(self) -> list[str]:
        """Return the execution modes the framework supports (FR-033)."""
        ...

    @abstractmethod
    def registered_services(self) -> list[str]:
        """Return the identities of every service registered in the Service Registry."""
        ...
