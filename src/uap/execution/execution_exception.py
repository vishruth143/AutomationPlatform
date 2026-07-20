class ExecutionContextError(Exception):
    """Base exception for execution-context-related errors."""


class NoActiveExecutionError(ExecutionContextError):
    """Raised when execution-scoped state is accessed with no execution bound."""

    def __init__(self) -> None:
        super().__init__(
            "No execution context is currently bound. "
            "Use bind_execution(context) before accessing execution-scoped state."
        )


class UnknownSubScopeError(ExecutionContextError):
    """Raised when a sub-scope is requested for a layer that has not been created."""

    def __init__(self, layer: str) -> None:
        self.layer = layer
        super().__init__(f"No sub-scope has been created for layer '{layer}'.")
