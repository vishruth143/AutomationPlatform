class AdapterManagerError(Exception):
    """Base exception for adapter-manager-related errors."""


class DuplicateAdapterRegistrationError(AdapterManagerError):
    """Raised when a second descriptor is registered under an identity that
    is already managed."""

    def __init__(self, identity: str) -> None:
        self.identity = identity
        super().__init__(f"An adapter is already registered under identity '{identity}'.")


class UnknownAdapterError(AdapterManagerError):
    """Raised when an operation targets an identity that has not been registered."""

    def __init__(self, identity: str) -> None:
        self.identity = identity
        super().__init__(f"No adapter is registered under identity '{identity}'.")


class AdapterNotReadyError(AdapterManagerError):
    """Raised when activation is attempted for an adapter that failed to load."""

    def __init__(self, identity: str, reason: str | None) -> None:
        self.identity = identity
        self.reason = reason
        detail = f": {reason}" if reason else ""
        super().__init__(f"Adapter '{identity}' is not ready for activation{detail}.")
