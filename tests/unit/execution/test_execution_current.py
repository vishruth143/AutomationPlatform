import threading

import pytest

from uap.execution.current import bind_execution, current_execution, try_current_execution
from uap.execution.execution_context import DefaultExecutionContext
from uap.execution.execution_exception import NoActiveExecutionError


def test_no_active_execution_by_default() -> None:
    assert try_current_execution() is None


def test_current_execution_raises_when_unbound() -> None:
    with pytest.raises(NoActiveExecutionError):
        current_execution()


def test_bind_execution_makes_context_current() -> None:
    context = DefaultExecutionContext(execution_id="run-1")

    with bind_execution(context):
        assert current_execution() is context

    assert try_current_execution() is None


def test_bind_execution_restores_previous_context_on_exit() -> None:
    outer = DefaultExecutionContext(execution_id="outer")
    inner = DefaultExecutionContext(execution_id="inner")

    with bind_execution(outer):
        with bind_execution(inner):
            assert current_execution() is inner

        assert current_execution() is outer


def test_concurrent_executions_are_isolated_across_threads() -> None:
    """Two threads binding different execution contexts must never observe
    each other's bound context (FR-038)."""
    observed: dict[str, str] = {}
    barrier = threading.Barrier(2)

    def run(execution_id: str) -> None:
        context = DefaultExecutionContext(execution_id=execution_id)
        with bind_execution(context):
            barrier.wait()  # ensure both threads are bound before either reads back
            observed[execution_id] = current_execution().execution_id

    thread_a = threading.Thread(target=run, args=("thread-a",))
    thread_b = threading.Thread(target=run, args=("thread-b",))

    thread_a.start()
    thread_b.start()
    thread_a.join()
    thread_b.join()

    assert observed == {"thread-a": "thread-a", "thread-b": "thread-b"}
