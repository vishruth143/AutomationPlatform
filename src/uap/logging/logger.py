from collections.abc import Callable
from typing import Any

from uap.contracts.logger import Logger as LoggerPort
from uap.contracts.logger import LogLevel
from uap.logging.log_record import LogRecord


def _format(record: LogRecord) -> str:
    fields = " ".join(f"{key}={value}" for key, value in record.fields.items())
    suffix = f" [{fields}]" if fields else ""
    return f"{record.level.name} {record.logger_name}: {record.message}{suffix}"


def default_sink(record: LogRecord) -> None:
    """Write a formatted log record to stdout."""
    print(_format(record))


class DefaultLogger(LoggerPort):
    """Framework-owned unified logger with configurable verbosity (FR-004, FR-005).

    Supports binding persistent fields (e.g. an execution correlation id) via
    `bind()`, without this module needing any knowledge of what an execution
    context is. Correlation (FR-006) is wired in by the `execution` module,
    which is allowed to depend on `logging` (never the other way around).
    """

    def __init__(
        self,
        name: str,
        level: LogLevel = LogLevel.INFO,
        fields: dict[str, Any] | None = None,
        sink: Callable[[LogRecord], None] | None = None,
    ) -> None:
        self._name = name
        self._level = level
        self._fields = dict(fields or {})
        self._sink = sink or default_sink

    def set_level(self, level: LogLevel) -> None:
        self._level = level

    def bind(self, **fields: Any) -> "DefaultLogger":
        """Return a new logger sharing this logger's name/level/sink, with the
        given fields merged into its persistent fields."""
        merged = {**self._fields, **fields}
        return DefaultLogger(self._name, self._level, merged, self._sink)

    def _emit(self, level: LogLevel, message: str, fields: dict[str, Any]) -> None:
        if level < self._level:
            return
        merged_fields = {**self._fields, **fields}
        self._sink(
            LogRecord(
                level=level,
                logger_name=self._name,
                message=message,
                fields=merged_fields,
            )
        )

    def debug(self, message: str, **fields: Any) -> None:
        self._emit(LogLevel.DEBUG, message, fields)

    def info(self, message: str, **fields: Any) -> None:
        self._emit(LogLevel.INFO, message, fields)

    def warning(self, message: str, **fields: Any) -> None:
        self._emit(LogLevel.WARNING, message, fields)

    def error(self, message: str, **fields: Any) -> None:
        self._emit(LogLevel.ERROR, message, fields)
