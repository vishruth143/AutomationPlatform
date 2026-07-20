from uap.adapter_manager.adapter_manager import DefaultAdapterManager
from uap.metadata.capability_registry import DefaultCapabilityRegistry
from uap.plugins.plugin_descriptor import ContractConformance, PluginDescriptor, ReadinessStatus
from uap.registry.service_registry import DefaultServiceRegistry


def _register_adapter(manager: DefaultAdapterManager, identity: str, layer: str) -> None:
    manager.register(
        PluginDescriptor(
            identity=identity,
            layer=layer,
            contract_conformance=ContractConformance.CONFORMANT,
            readiness_status=ReadinessStatus.LOADED,
        )
    )


def test_registered_adapters_returns_every_managed_descriptor() -> None:
    adapter_manager = DefaultAdapterManager()
    _register_adapter(adapter_manager, "ui.playwright", "ui")
    _register_adapter(adapter_manager, "api.http", "api")
    registry = DefaultCapabilityRegistry(adapter_manager, DefaultServiceRegistry())

    identities = {descriptor.identity for descriptor in registry.registered_adapters()}

    assert identities == {"ui.playwright", "api.http"}


def test_supported_layers_returns_distinct_sorted_layers() -> None:
    adapter_manager = DefaultAdapterManager()
    _register_adapter(adapter_manager, "ui.playwright", "ui")
    _register_adapter(adapter_manager, "ui.selenium", "ui")
    _register_adapter(adapter_manager, "api.http", "api")
    registry = DefaultCapabilityRegistry(adapter_manager, DefaultServiceRegistry())

    assert registry.supported_layers() == ["api", "ui"]


def test_supported_execution_modes_includes_single_and_combined() -> None:
    registry = DefaultCapabilityRegistry(DefaultAdapterManager(), DefaultServiceRegistry())

    assert registry.supported_execution_modes() == ["single_layer", "combined"]


def test_registered_services_delegates_to_service_registry() -> None:
    service_registry = DefaultServiceRegistry()
    service_registry.register("clock", object())
    registry = DefaultCapabilityRegistry(DefaultAdapterManager(), service_registry)

    assert registry.registered_services() == ["clock"]
