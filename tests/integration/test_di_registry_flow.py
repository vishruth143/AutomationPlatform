"""Integration test for User Story 3 (P3): Dependency Injection & Service Registry.

Validates quickstart.md §3 — a registered service is resolved transparently
via the DI container, a duplicate registration is flagged rather than
silently overwritten, and an unregistered lookup returns a clear error.
"""

import pytest

from uap.di.dependency_container import DefaultDependencyContainer
from uap.registry.registry_exception import (
    DuplicateServiceRegistrationError,
    ServiceNotRegisteredError,
)
from uap.registry.service_registry import DefaultServiceRegistry


class _Clock:
    def now(self) -> str:
        return "now"


def test_di_resolves_a_declared_dependency_without_manual_construction() -> None:
    container = DefaultDependencyContainer()
    container.register("clock", lambda: _Clock(), singleton=True)

    resolved = container.resolve("clock")

    assert isinstance(resolved, _Clock)


def test_registry_flags_a_conflicting_second_registration() -> None:
    registry = DefaultServiceRegistry()
    registry.register("clock", _Clock())

    with pytest.raises(DuplicateServiceRegistrationError):
        registry.register("clock", _Clock())


def test_registry_reports_a_clear_error_for_an_unregistered_lookup() -> None:
    registry = DefaultServiceRegistry()

    with pytest.raises(ServiceNotRegisteredError):
        registry.resolve("unknown")
