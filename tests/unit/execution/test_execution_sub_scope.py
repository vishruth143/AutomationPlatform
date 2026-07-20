from uap.execution.execution_sub_scope import ExecutionSubScope
from uap.execution.failure_state import FailureState


def test_starts_pending() -> None:
    scope = ExecutionSubScope("ui")

    assert scope.failure_state == FailureState.PENDING


def test_mark_succeeded() -> None:
    scope = ExecutionSubScope("ui")

    scope.mark_succeeded()

    assert scope.failure_state == FailureState.SUCCEEDED


def test_mark_failed() -> None:
    scope = ExecutionSubScope("ui")

    scope.mark_failed()

    assert scope.failure_state == FailureState.FAILED


def test_failure_state_is_independent_between_scopes() -> None:
    ui_scope = ExecutionSubScope("ui")
    api_scope = ExecutionSubScope("api")

    ui_scope.mark_failed()

    assert ui_scope.failure_state == FailureState.FAILED
    assert api_scope.failure_state == FailureState.PENDING


def test_get_and_set_scoped_state() -> None:
    scope = ExecutionSubScope("ui")

    scope.set("page", "login")

    assert scope.get("page") == "login"


def test_get_returns_default_when_key_missing() -> None:
    scope = ExecutionSubScope("ui")

    assert scope.get("missing", "fallback") == "fallback"
