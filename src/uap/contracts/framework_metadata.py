from abc import ABC, abstractmethod

from uap.plugins.plugin_descriptor import PluginDescriptor


class FrameworkMetadata(ABC):
    """Exposes, read-only, identifying information about the running framework:
    its version, registered plugins/adapters/services, supported automation
    layers, and runtime environment information (FR-037).
    """

    @abstractmethod
    def version(self) -> str:
        """Return the framework's version string."""
        ...

    @abstractmethod
    def registered_adapters(self) -> list[PluginDescriptor]:
        """Return the descriptor of every currently managed adapter."""
        ...

    @abstractmethod
    def registered_services(self) -> list[str]:
        """Return the identities of every registered shared service."""
        ...

    @abstractmethod
    def supported_layers(self) -> list[str]:
        """Return the distinct automation layers served by registered adapters."""
        ...

    @abstractmethod
    def runtime_environment(self) -> dict[str, str]:
        """Return information describing the runtime environment (e.g. Python version, platform)."""
        ...
