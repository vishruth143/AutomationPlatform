from dataclasses import dataclass, field
from typing import Any

from uap.contracts.logger import LogLevel


@dataclass
class LogRecord:
    """A single emitted log entry."""

    level: LogLevel
    logger_name: str
    message: str
    fields: dict[str, Any] = field(default_factory=dict)
