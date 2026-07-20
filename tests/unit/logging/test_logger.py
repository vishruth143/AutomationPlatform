from uap.contracts.logger import LogLevel
from uap.logging.log_record import LogRecord
from uap.logging.logger import DefaultLogger


def _capture() -> tuple[list[LogRecord], DefaultLogger]:
    records: list[LogRecord] = []
    logger = DefaultLogger("test", sink=records.append)
    return records, logger


def test_info_emits_a_record_by_default() -> None:
    records, logger = _capture()

    logger.info("starting run")

    assert len(records) == 1
    assert records[0].level == LogLevel.INFO
    assert records[0].logger_name == "test"
    assert records[0].message == "starting run"


def test_debug_is_suppressed_at_default_info_level() -> None:
    records, logger = _capture()

    logger.debug("verbose detail")

    assert records == []


def test_set_level_changes_verbosity_without_changing_caller_code() -> None:
    """FR-005: verbosity is configurable without touching consuming code."""
    records, logger = _capture()

    logger.set_level(LogLevel.DEBUG)
    logger.debug("verbose detail")

    assert len(records) == 1
    assert records[0].level == LogLevel.DEBUG


def test_warning_and_error_are_emitted_above_info_level() -> None:
    records, logger = _capture()

    logger.warning("something odd")
    logger.error("something broke")

    assert [record.level for record in records] == [LogLevel.WARNING, LogLevel.ERROR]


def test_extra_fields_are_attached_to_the_record() -> None:
    records, logger = _capture()

    logger.info("navigated", page="login")

    assert records[0].fields == {"page": "login"}


def test_bind_adds_persistent_fields_to_subsequent_calls() -> None:
    records, logger = _capture()

    bound = logger.bind(correlation_id="run-123")
    bound.info("navigated")

    assert records[0].fields == {"correlation_id": "run-123"}


def test_bind_does_not_mutate_the_original_logger() -> None:
    records, logger = _capture()

    logger.bind(correlation_id="run-123")
    logger.info("navigated")

    assert records[0].fields == {}


def test_bind_merges_persistent_fields_with_per_call_fields() -> None:
    records, logger = _capture()

    bound = logger.bind(correlation_id="run-123")
    bound.info("navigated", page="login")

    assert records[0].fields == {"correlation_id": "run-123", "page": "login"}
