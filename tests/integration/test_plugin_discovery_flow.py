"""Integration test for User Story 2 (P2): Plugin & Adapter Discovery.

Validates quickstart.md §2 — a conforming plugin becomes available without
any change to Core code, while a non-conforming plugin's failure is
reported without blocking discovery of the rest.
"""

from uap.adapter_manager.adapter_manager import DefaultAdapterManager
from uap.adapter_manager.discovery_integration import register_discovered_adapters
from uap.plugins.plugin_descriptor import ReadinessStatus
from uap.plugins.plugin_discovery import PluginDiscovery


def test_discovery_activates_a_conforming_plugin_and_isolates_a_bad_one() -> None:
    discovery = PluginDiscovery()
    descriptors = discovery.discover(
        ["integration_fixture_plugins:ValidUiPlugin", "integration_fixture_plugins:NotAPlugin"]
    )
    adapter_manager = DefaultAdapterManager()

    register_discovered_adapters(adapter_manager, descriptors)

    assert adapter_manager.is_active("ui.sample") is True

    failed = [d for d in descriptors if d.readiness_status is ReadinessStatus.FAILED]
    assert len(failed) == 1
    assert adapter_manager.is_active(failed[0].identity) is False


def test_discovery_with_no_targets_for_a_layer_completes_normally() -> None:
    discovery = PluginDiscovery()

    descriptors = discovery.discover([])

    assert descriptors == []
