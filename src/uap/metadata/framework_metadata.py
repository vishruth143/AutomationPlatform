import platform

from uap.contracts.capability_registry import CapabilityRegistry
from uap.contracts.framework_metadata import FrameworkMetadata as FrameworkMetadataPort
from uap.plugins.plugin_descriptor import PluginDescriptor


class DefaultFrameworkMetadata(FrameworkMetadataPort):
    """Framework identity and runtime-environment information, delegating all
    "what's available" questions to a `CapabilityRegistry` rather than
    duplicating that read-only access itself.
    """

    def __init__(self, version: str, capability_registry: CapabilityRegistry) -> None:
        self._version = version
        self._capability_registry = capability_registry

    def version(self) -> str:
        return self._version

    def registered_adapters(self) -> list[PluginDescriptor]:
        return self._capability_registry.registered_adapters()

    def registered_services(self) -> list[str]:
        return self._capability_registry.registered_services()

    def supported_layers(self) -> list[str]:
        return self._capability_registry.supported_layers()

    def runtime_environment(self) -> dict[str, str]:
        return {
            "python_version": platform.python_version(),
            "platform": platform.platform(),
        }
