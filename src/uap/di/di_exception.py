class DependencyContainerError(Exception):
    """Base exception for dependency-injection-container-related errors."""


class DependencyNotRegisteredError(DependencyContainerError):
    """Raised when a requested dependency key has not been registered."""

    def __init__(self, key: object) -> None:
        self.key = key
        super().__init__(f"No dependency is registered for key '{key}'.")
