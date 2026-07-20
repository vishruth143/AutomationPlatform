from abc import ABC, abstractmethod
from typing import Any


class ServiceRegistry(ABC):
    """Registry where shared services can be registered and looked up by identity."""

    @abstractmethod
    def register(self, identity: str, service: Any) -> None:
        """Register a service under an identity.

        Must reject a second registration under an identity that is already
        registered rather than silently replacing it (FR-017).
        """
        ...

    @abstractmethod
    def resolve(self, identity: str) -> Any:
        """Return the service registered under an identity.

        Must report a clear error if the identity has not been registered (FR-018).
        """
        ...

    @abstractmethod
    def is_registered(self, identity: str) -> bool:
        """Return True if a service is registered under the given identity."""
        ...

    @abstractmethod
    def identities(self) -> list[str]:
        """Return all currently registered service identities."""
        ...
