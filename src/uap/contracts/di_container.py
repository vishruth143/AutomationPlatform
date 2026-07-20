from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import Any


class DependencyContainer(ABC):
    """Resolves and hands components their declared dependencies (FR-010).

    Unlike the Service Registry, a dependency container is expected to allow
    a registration to be substituted or reconfigured (for example, for testing
    or an alternate adapter) without altering the logic of components that
    depend on it (FR-011) — registering the same key twice overrides rather
    than conflicts.
    """

    @abstractmethod
    def register(
        self,
        key: Any,
        factory: Callable[[], Any],
        *,
        singleton: bool = False,
    ) -> None:
        """Register a factory that produces a dependency for `key`.

        Registering the same key again replaces the previous registration.
        """
        ...

    @abstractmethod
    def register_instance(self, key: Any, instance: Any) -> None:
        """Register a ready-made instance as the singleton dependency for `key`."""
        ...

    @abstractmethod
    def resolve(self, key: Any) -> Any:
        """Return the dependency registered for `key`.

        Must report a clear error if `key` has not been registered.
        """
        ...

    @abstractmethod
    def is_registered(self, key: Any) -> bool:
        """Return True if a dependency is registered for `key`."""
        ...
