from uap.contracts.adapter_manager import AdapterManager
from uap.plugins.plugin_descriptor import PluginDescriptor, ReadinessStatus


def register_discovered_adapters(
    adapter_manager: AdapterManager, descriptors: list[PluginDescriptor]
) -> None:
    """Register every discovered descriptor with the Adapter Manager, then
    activate each one that loaded successfully (FR-007–009, FR-042).

    A descriptor whose readiness status is not `LOADED` (discovery or
    contract-conformance validation failed) is still registered - so its
    failure remains visible via status and health reporting - but is left
    inactive rather than activated.
    """
    for descriptor in descriptors:
        adapter_manager.register(descriptor)
        if descriptor.readiness_status is ReadinessStatus.LOADED:
            adapter_manager.activate(descriptor.identity)
