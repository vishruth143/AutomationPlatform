from uap.adapter_manager.adapter_manager import DefaultAdapterManager
from uap.metadata.capability_registry import DefaultCapabilityRegistry
from uap.metadata.framework_metadata import DefaultFrameworkMetadata
from uap.plugins.plugin_descriptor import ContractConformance, PluginDescriptor, ReadinessStatus
from uap.registry.service_registry import DefaultServiceRegistry


def _capability_registry() -> DefaultCapabilityRegistry:
    adapter_manager = DefaultAdapterManager()
    adapter_manager.register(
        PluginDescriptor(
            identity="ui.playwright",
            layer="ui",
            contract_conformance=ContractConformance.CONFORMANT,
            readiness_status=ReadinessStatus.LOADED,
        )
    )
    service_registry = DefaultServiceRegistry()
    service_registry.register("clock", object())
    return DefaultCapabilityRegistry(adapter_manager, service_registry)


def test_version_returns_the_configured_version_string() -> None:
    metadata = DefaultFrameworkMetadata("1.0.0", _capability_registry())

    assert metadata.version() == "1.0.0"


def test_registered_adapters_delegates_to_capability_registry() -> None:
    metadata = DefaultFrameworkMetadata("1.0.0", _capability_registry())

    identities = {descriptor.identity for descriptor in metadata.registered_adapters()}

    assert identities == {"ui.playwright"}


def test_registered_services_delegates_to_capability_registry() -> None:
    metadata = DefaultFrameworkMetadata("1.0.0", _capability_registry())

    assert metadata.registered_services() == ["clock"]


def test_supported_layers_delegates_to_capability_registry() -> None:
    metadata = DefaultFrameworkMetadata("1.0.0", _capability_registry())

    assert metadata.supported_layers() == ["ui"]


def test_runtime_environment_reports_python_version_and_platform() -> None:
    metadata = DefaultFrameworkMetadata("1.0.0", _capability_registry())

    environment = metadata.runtime_environment()

    assert "python_version" in environment
    assert "platform" in environment
