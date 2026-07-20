from abc import ABC, abstractmethod
from enum import IntEnum
from typing import Any


class LogLevel(IntEnum):
    """Logging verbosity levels; higher values are more severe (FR-005)."""

    DEBUG = 10
    INFO = 20
    WARNING = 30
    ERROR = 40


class Logger(ABC):
    """Unified logging capability usable identically by every automation layer (FR-004)."""

    @abstractmethod
    def set_level(self, level: LogLevel) -> None:
        """Change the minimum verbosity level this logger emits (FR-005)."""
        ...

    @abstractmethod
    def bind(self, **fields: Any) -> "Logger":
        """Return a new logger that always includes the given fields (for example,
        a correlation id) on every subsequent log call (FR-006)."""
        ...

    @abstractmethod
    def debug(self, message: str, **fields: Any) -> None: ...

    @abstractmethod
    def info(self, message: str, **fields: Any) -> None: ...

    @abstractmethod
    def warning(self, message: str, **fields: Any) -> None: ...

    @abstractmethod
    def error(self, message: str, **fields: Any) -> None: ...
