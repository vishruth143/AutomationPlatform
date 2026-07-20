import pytest

from uap.execution.correlated_logging import get_correlated_logger
from uap.execution.current import bind_execution
from uap.execution.execution_context import DefaultExecutionContext
from uap.execution.execution_exception import NoActiveExecutionError
from uap.logging.logger import DefaultLogger


def test_correlated_logger_binds_current_execution_id() -> None:
    records = []
    logger = DefaultLogger("test", sink=records.append)
    context = DefaultExecutionContext(execution_id="run-123")

    with bind_execution(context):
        correlated = get_correlated_logger(logger)
        correlated.info("navigated")

    assert records[0].fields == {"correlation_id": "run-123"}


def test_correlated_logger_raises_when_no_execution_is_bound() -> None:
    logger = DefaultLogger("test")

    with pytest.raises(NoActiveExecutionError):
        get_correlated_logger(logger)
