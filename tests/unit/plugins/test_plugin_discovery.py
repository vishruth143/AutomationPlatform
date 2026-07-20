from uap.plugins.plugin_descriptor import ContractConformance, ReadinessStatus
from uap.plugins.plugin_discovery import PluginDiscovery


def test_discover_returns_loaded_descriptor_for_a_conforming_plugin() -> None:
    discovery = PluginDiscovery()

    [descriptor] = discovery.discover(["fixture_plugins:ValidPlugin"])

    assert descriptor.identity == "ui.valid"
    assert descriptor.layer == "ui"
    assert descriptor.contract_conformance == ContractConformance.CONFORMANT
    assert descriptor.readiness_status == ReadinessStatus.LOADED


def test_discover_isolates_a_non_conforming_plugin() -> None:
    discovery = PluginDiscovery()

    [descriptor] = discovery.discover(["fixture_plugins:NotAPlugin"])

    assert descriptor.contract_conformance == ContractConformance.NON_CONFORMANT
    assert descriptor.readiness_status == ReadinessStatus.FAILED
    assert descriptor.failure_reason is not None


def test_discover_isolates_a_plugin_that_raises_while_being_inspected() -> None:
    discovery = PluginDiscovery()

    [descriptor] = discovery.discover(["fixture_plugins:BrokenPlugin"])

    assert descriptor.readiness_status == ReadinessStatus.FAILED
    assert descriptor.failure_reason == "boom"


def test_discover_isolates_an_unimportable_module() -> None:
    discovery = PluginDiscovery()

    [descriptor] = discovery.discover(["does.not.exist:Whatever"])

    assert descriptor.readiness_status == ReadinessStatus.FAILED


def test_discover_isolates_a_malformed_target() -> None:
    discovery = PluginDiscovery()

    [descriptor] = discovery.discover(["not-a-valid-target"])

    assert descriptor.readiness_status == ReadinessStatus.FAILED


def test_discover_continues_after_one_failure() -> None:
    discovery = PluginDiscovery()

    descriptors = discovery.discover(["fixture_plugins:NotAPlugin", "fixture_plugins:ValidPlugin"])

    assert descriptors[0].readiness_status == ReadinessStatus.FAILED
    assert descriptors[1].readiness_status == ReadinessStatus.LOADED
