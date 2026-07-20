from uap.adapter_manager.adapter_manager import DefaultAdapterManager
from uap.adapter_manager.discovery_integration import register_discovered_adapters
from uap.plugins.plugin_descriptor import ContractConformance, PluginDescriptor, ReadinessStatus


def test_loaded_descriptors_are_registered_and_activated() -> None:
    manager = DefaultAdapterManager()
    descriptor = PluginDescriptor(
        identity="ui.playwright",
        layer="ui",
        contract_conformance=ContractConformance.CONFORMANT,
        readiness_status=ReadinessStatus.LOADED,
    )

    register_discovered_adapters(manager, [descriptor])

    assert manager.is_active("ui.playwright") is True


def test_failed_descriptors_are_registered_but_left_inactive() -> None:
    manager = DefaultAdapterManager()
    descriptor = PluginDescriptor(
        identity="ui.broken",
        layer="ui",
        contract_conformance=ContractConformance.NON_CONFORMANT,
        readiness_status=ReadinessStatus.FAILED,
        failure_reason="boom",
    )

    register_discovered_adapters(manager, [descriptor])

    assert manager.is_active("ui.broken") is False
    assert manager.status("ui.broken").descriptor.failure_reason == "boom"


def test_multiple_descriptors_are_all_registered() -> None:
    manager = DefaultAdapterManager()
    descriptors = [
        PluginDescriptor(
            identity="ui.playwright",
            layer="ui",
            contract_conformance=ContractConformance.CONFORMANT,
            readiness_status=ReadinessStatus.LOADED,
        ),
        PluginDescriptor(
            identity="api.broken",
            layer="api",
            contract_conformance=ContractConformance.NON_CONFORMANT,
            readiness_status=ReadinessStatus.FAILED,
            failure_reason="missing execute()",
        ),
    ]

    register_discovered_adapters(manager, descriptors)

    identities = {status.descriptor.identity for status in manager.statuses()}
    assert identities == {"ui.playwright", "api.broken"}
