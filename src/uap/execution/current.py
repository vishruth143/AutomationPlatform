from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar, Token

from uap.execution.execution_context import DefaultExecutionContext
from uap.execution.execution_exception import NoActiveExecutionError

_current_execution: ContextVar[DefaultExecutionContext | None] = ContextVar(
    "current_execution", default=None
)


@contextmanager
def bind_execution(context: DefaultExecutionContext) -> Iterator[DefaultExecutionContext]:
    """Bind an execution context as current for the duration of the with-block.

    Isolated per asyncio task and per thread, so concurrently running
    executions never observe each other's bound context (FR-038). The
    previously bound context (if any) is restored on exit, so contexts can
    be nested.
    """
    token: Token[DefaultExecutionContext | None] = _current_execution.set(context)
    try:
        yield context
    finally:
        _current_execution.reset(token)


def current_execution() -> DefaultExecutionContext:
    """Return the execution context bound in the current task/thread.

    Raises `NoActiveExecutionError` if no execution is currently bound.
    """
    context = _current_execution.get()
    if context is None:
        raise NoActiveExecutionError()
    return context


def try_current_execution() -> DefaultExecutionContext | None:
    """Return the execution context bound in the current task/thread, or None."""
    return _current_execution.get()
