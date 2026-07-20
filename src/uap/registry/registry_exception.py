class ServiceRegistryError(Exception):
    """Base exception for service-registry-related errors."""


class DuplicateServiceRegistrationError(ServiceRegistryError):
    """Raised when a second service is registered under an identity that is
    already registered (FR-017). The existing registration is never silently
    replaced."""

    def __init__(self, identity: str) -> None:
        self.identity = identity
        super().__init__(
            f"A service is already registered under identity '{identity}'. "
            "Remove or rename the conflicting registration instead of "
            "re-registering the same identity."
        )


class ServiceNotRegisteredError(ServiceRegistryError):
    """Raised when a requested service identity has not been registered (FR-018)."""

    def __init__(self, identity: str) -> None:
        self.identity = identity
        super().__init__(f"No service is registered under identity '{identity}'.")
