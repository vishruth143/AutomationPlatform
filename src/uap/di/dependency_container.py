from collections.abc import Callable
from typing import Any

from uap.contracts.di_container import DependencyContainer as DependencyContainerPort
from uap.di.di_exception import DependencyNotRegisteredError


class DefaultDependencyContainer(DependencyContainerPort):
    """Framework-owned dependency injection container (FR-010).

    Components declare a dependency key and receive the resolved instance
    without constructing it directly. A key's registration can always be
    replaced (substitution/reconfiguration, e.g. for testing), so components
    depending on that key never need to change (FR-011).
    """

    def __init__(self) -> None:
        self._factories: dict[Any, Callable[[], Any]] = {}
        self._singleton_flags: dict[Any, bool] = {}
        self._singleton_instances: dict[Any, Any] = {}

    def register(
        self,
        key: Any,
        factory: Callable[[], Any],
        *,
        singleton: bool = False,
    ) -> None:
        """Register a factory that produces a dependency for `key`.

        Replaces any previous registration for the same key, including any
        cached singleton instance from a prior registration.
        """
        self._factories[key] = factory
        self._singleton_flags[key] = singleton
        self._singleton_instances.pop(key, None)

    def register_instance(self, key: Any, instance: Any) -> None:
        """Register a ready-made instance as the singleton dependency for `key`."""
        self.register(key, lambda: instance, singleton=True)
        self._singleton_instances[key] = instance

    def resolve(self, key: Any) -> Any:
        """Return the dependency registered for `key`.

        Raises `DependencyNotRegisteredError` if `key` has not been registered.
        """
        if key not in self._factories:
            raise DependencyNotRegisteredError(key)

        if self._singleton_flags[key]:
            if key not in self._singleton_instances:
                self._singleton_instances[key] = self._factories[key]()
            return self._singleton_instances[key]

        return self._factories[key]()

    def is_registered(self, key: Any) -> bool:
        return key in self._factories
