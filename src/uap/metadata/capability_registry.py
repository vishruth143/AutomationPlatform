from uap.contracts.adapter_manager import AdapterManager
from uap.contracts.capability_registry import CapabilityRegistry as CapabilityRegistryPort
from uap.contracts.service_registry import ServiceRegistry
from uap.plugins.plugin_descriptor import PluginDescriptor


class DefaultCapabilityRegistry(CapabilityRegistryPort):
    """Read-only view over the Adapter Manager and Service Registry, answering
    "what's available" without ever mutating either module's state.

    Note: plan.md's module-boundary table lists `metadata`'s allowed
    dependencies as `plugins` (read-only descriptors) and `registry`
    (read-only), but its Dependencies section explicitly states the
    Capability Registry depends on the Adapter Manager (T036) for adapter
    data, mirroring the same read-only `adapter_manager` access already
    granted to `health`. Plugin Discovery (Phase 3) does not yet maintain a
    live collection of descriptors, so the Adapter Manager - which already
    holds one via `statuses()` - is the correct, read-only source today.
    """

    def __init__(self, adapter_manager: AdapterManager, service_registry: ServiceRegistry) -> None:
        self._adapter_manager = adapter_manager
        self._service_registry = service_registry

    def registered_adapters(self) -> list[PluginDescriptor]:
        return [status.descriptor for status in self._adapter_manager.statuses()]

    def supported_layers(self) -> list[str]:
        return sorted({descriptor.layer for descriptor in self.registered_adapters()})

    def supported_execution_modes(self) -> list[str]:
        return ["single_layer", "combined"]

    def registered_services(self) -> list[str]:
        return self._service_registry.identities()
