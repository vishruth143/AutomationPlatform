import pytest

from uap.adapter_manager.adapter_manager import DefaultAdapterManager
from uap.adapter_manager.adapter_manager_exception import (
    AdapterNotReadyError,
    DuplicateAdapterRegistrationError,
    UnknownAdapterError,
)
from uap.plugins.plugin_descriptor import ContractConformance, PluginDescriptor, ReadinessStatus


def _loaded_descriptor(identity: str = "ui.playwright", layer: str = "ui") -> PluginDescriptor:
    return PluginDescriptor(
        identity=identity,
        layer=layer,
        contract_conformance=ContractConformance.CONFORMANT,
        readiness_status=ReadinessStatus.LOADED,
    )


def _failed_descriptor(identity: str = "ui.broken", layer: str = "ui") -> PluginDescriptor:
    return PluginDescriptor(
        identity=identity,
        layer=layer,
        contract_conformance=ContractConformance.NON_CONFORMANT,
        readiness_status=ReadinessStatus.FAILED,
        failure_reason="missing required method 'execute'",
    )


def test_registered_adapter_starts_inactive() -> None:
    manager = DefaultAdapterManager()

    manager.register(_loaded_descriptor())

    assert manager.is_active("ui.playwright") is False


def test_activate_makes_a_ready_adapter_active() -> None:
    manager = DefaultAdapterManager()
    manager.register(_loaded_descriptor())

    manager.activate("ui.playwright")

    assert manager.is_active("ui.playwright") is True


def test_deactivate_makes_an_active_adapter_inactive() -> None:
    manager = DefaultAdapterManager()
    manager.register(_loaded_descriptor())
    manager.activate("ui.playwright")

    manager.deactivate("ui.playwright")

    assert manager.is_active("ui.playwright") is False


def test_activate_raises_when_adapter_failed_to_load() -> None:
    manager = DefaultAdapterManager()
    manager.register(_failed_descriptor())

    with pytest.raises(AdapterNotReadyError):
        manager.activate("ui.broken")


def test_duplicate_registration_is_rejected() -> None:
    manager = DefaultAdapterManager()
    manager.register(_loaded_descriptor())

    with pytest.raises(DuplicateAdapterRegistrationError):
        manager.register(_loaded_descriptor())


def test_operations_on_unknown_identity_raise_clear_error() -> None:
    manager = DefaultAdapterManager()

    with pytest.raises(UnknownAdapterError):
        manager.activate("unknown")

    with pytest.raises(UnknownAdapterError):
        manager.deactivate("unknown")

    with pytest.raises(UnknownAdapterError):
        manager.is_active("unknown")

    with pytest.raises(UnknownAdapterError):
        manager.status("unknown")


def test_status_reflects_descriptor_and_activation_state() -> None:
    manager = DefaultAdapterManager()
    descriptor = _loaded_descriptor()
    manager.register(descriptor)
    manager.activate("ui.playwright")

    status = manager.status("ui.playwright")

    assert status.descriptor is descriptor
    assert status.active is True


def test_statuses_lists_every_managed_adapter() -> None:
    manager = DefaultAdapterManager()
    manager.register(_loaded_descriptor("ui.playwright", "ui"))
    manager.register(_loaded_descriptor("api.http", "api"))

    identities = {status.descriptor.identity for status in manager.statuses()}

    assert identities == {"ui.playwright", "api.http"}
