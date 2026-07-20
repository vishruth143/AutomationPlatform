from dataclasses import dataclass, field
from typing import Any


@dataclass
class Event:
    """A notification published by one component and consumed by zero or more
    subscribed components (FR-012, FR-013)."""

    event_type: str
    payload: Any = None
    originating_execution: str | None = field(default=None)
