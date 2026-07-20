from typing import Any

from uap.contracts.service_registry import ServiceRegistry as ServiceRegistryPort
from uap.registry.registry_exception import (
    DuplicateServiceRegistrationError,
    ServiceNotRegisteredError,
)


class DefaultServiceRegistry(ServiceRegistryPort):
    """Registry where shared services can be registered and looked up by identity
    from any automation layer or plugin (FR-016).

    Registration is one-shot per identity: a conflicting second registration
    is flagged rather than silently replacing the first (FR-017).
    """

    def __init__(self) -> None:
        self._services: dict[str, Any] = {}

    def register(self, identity: str, service: Any) -> None:
        """Register a service under an identity.

        Raises `DuplicateServiceRegistrationError` if the identity is already registered.
        """
        if identity in self._services:
            raise DuplicateServiceRegistrationError(identity)

        self._services[identity] = service

    def resolve(self, identity: str) -> Any:
        """Return the service registered under an identity.

        Raises `ServiceNotRegisteredError` if the identity has not been registered.
        """
        if identity not in self._services:
            raise ServiceNotRegisteredError(identity)

        return self._services[identity]

    def is_registered(self, identity: str) -> bool:
        return identity in self._services

    def identities(self) -> list[str]:
        return sorted(self._services.keys())
