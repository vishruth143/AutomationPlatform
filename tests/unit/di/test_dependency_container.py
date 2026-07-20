import pytest

from uap.di.dependency_container import DefaultDependencyContainer
from uap.di.di_exception import DependencyNotRegisteredError


class Greeter:
    def __init__(self, name: str) -> None:
        self.name = name


def test_resolve_calls_factory() -> None:
    container = DefaultDependencyContainer()

    container.register("greeter", lambda: Greeter("world"))

    resolved = container.resolve("greeter")

    assert isinstance(resolved, Greeter)
    assert resolved.name == "world"


def test_transient_registration_creates_a_new_instance_each_time() -> None:
    container = DefaultDependencyContainer()

    container.register("greeter", lambda: Greeter("world"))

    first = container.resolve("greeter")
    second = container.resolve("greeter")

    assert first is not second


def test_singleton_registration_reuses_the_same_instance() -> None:
    container = DefaultDependencyContainer()

    container.register("greeter", lambda: Greeter("world"), singleton=True)

    first = container.resolve("greeter")
    second = container.resolve("greeter")

    assert first is second


def test_register_instance_always_resolves_the_same_object() -> None:
    container = DefaultDependencyContainer()
    instance = Greeter("world")

    container.register_instance("greeter", instance)

    assert container.resolve("greeter") is instance


def test_registering_the_same_key_again_substitutes_the_dependency() -> None:
    """FR-011: a dependency can be substituted without touching dependents."""
    container = DefaultDependencyContainer()

    container.register("greeter", lambda: Greeter("real"))
    container.register("greeter", lambda: Greeter("fake"))

    assert container.resolve("greeter").name == "fake"


def test_re_registering_clears_a_previously_cached_singleton() -> None:
    container = DefaultDependencyContainer()

    container.register("greeter", lambda: Greeter("real"), singleton=True)
    container.resolve("greeter")  # populate the cached singleton

    container.register("greeter", lambda: Greeter("fake"), singleton=True)

    assert container.resolve("greeter").name == "fake"


def test_is_registered_reflects_registration_state() -> None:
    container = DefaultDependencyContainer()

    assert container.is_registered("greeter") is False

    container.register("greeter", lambda: Greeter("world"))

    assert container.is_registered("greeter") is True


def test_resolving_unregistered_key_raises_clear_error() -> None:
    container = DefaultDependencyContainer()

    with pytest.raises(DependencyNotRegisteredError):
        container.resolve("missing")
