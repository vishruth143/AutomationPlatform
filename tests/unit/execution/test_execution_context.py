import pytest

from uap.execution.execution_context import DefaultExecutionContext
from uap.execution.execution_exception import UnknownSubScopeError
from uap.execution.lifecycle_stage import LifecycleStage


def test_execution_id_is_auto_generated_and_unique() -> None:
    first = DefaultExecutionContext()
    second = DefaultExecutionContext()

    assert first.execution_id
    assert first.execution_id != second.execution_id


def test_execution_id_can_be_provided_explicitly() -> None:
    context = DefaultExecutionContext(execution_id="run-123")

    assert context.execution_id == "run-123"


def test_starts_in_initialization_stage() -> None:
    context = DefaultExecutionContext()

    assert context.lifecycle_stage == LifecycleStage.INITIALIZATION


def test_lifecycle_stage_can_be_advanced() -> None:
    context = DefaultExecutionContext()

    context.set_lifecycle_stage(LifecycleStage.EXECUTION)

    assert context.lifecycle_stage == LifecycleStage.EXECUTION


def test_get_and_set_shared_state() -> None:
    context = DefaultExecutionContext()

    context.set("browser", "chromium")

    assert context.get("browser") == "chromium"


def test_get_returns_default_when_key_missing() -> None:
    context = DefaultExecutionContext()

    assert context.get("missing", "fallback") == "fallback"


def test_create_sub_scope_returns_same_instance_on_repeat_call() -> None:
    context = DefaultExecutionContext()

    first = context.create_sub_scope("ui")
    second = context.create_sub_scope("ui")

    assert first is second


def test_sub_scopes_are_independent_per_layer() -> None:
    context = DefaultExecutionContext()

    ui_scope = context.create_sub_scope("ui")
    api_scope = context.create_sub_scope("api")

    ui_scope.set("page", "login")
    api_scope.set("endpoint", "/login")

    assert ui_scope.get("page") == "login"
    assert api_scope.get("endpoint") == "/login"
    assert ui_scope.get("endpoint") is None


def test_get_sub_scope_raises_when_not_created() -> None:
    context = DefaultExecutionContext()

    with pytest.raises(UnknownSubScopeError):
        context.get_sub_scope("mobile")


def test_sub_scopes_lists_all_created_scopes() -> None:
    context = DefaultExecutionContext()

    context.create_sub_scope("ui")
    context.create_sub_scope("api")

    layers = {scope.layer for scope in context.sub_scopes()}
    assert layers == {"ui", "api"}
