import pytest

from uap.registry.registry_exception import (
    DuplicateServiceRegistrationError,
    ServiceNotRegisteredError,
)
from uap.registry.service_registry import DefaultServiceRegistry


def test_register_and_resolve_a_service() -> None:
    registry = DefaultServiceRegistry()
    service = object()

    registry.register("browser-adapter", service)

    assert registry.resolve("browser-adapter") is service


def test_is_registered_reflects_registration_state() -> None:
    registry = DefaultServiceRegistry()

    assert registry.is_registered("browser-adapter") is False

    registry.register("browser-adapter", object())

    assert registry.is_registered("browser-adapter") is True


def test_duplicate_registration_is_rejected_and_original_kept() -> None:
    registry = DefaultServiceRegistry()
    original = object()

    registry.register("browser-adapter", original)

    with pytest.raises(DuplicateServiceRegistrationError):
        registry.register("browser-adapter", object())

    assert registry.resolve("browser-adapter") is original


def test_resolving_unregistered_identity_raises_clear_error() -> None:
    registry = DefaultServiceRegistry()

    with pytest.raises(ServiceNotRegisteredError):
        registry.resolve("missing-service")


def test_identities_lists_all_registered_services() -> None:
    registry = DefaultServiceRegistry()

    registry.register("browser-adapter", object())
    registry.register("http-client", object())

    assert registry.identities() == ["browser-adapter", "http-client"]
