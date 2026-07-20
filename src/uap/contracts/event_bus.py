from abc import ABC, abstractmethod
from collections.abc import Callable

from uap.events.event import Event


class EventBus(ABC):
    """Lets components publish events and other components subscribe to them
    without either side knowing the other directly (FR-012)."""

    @abstractmethod
    def subscribe(self, event_type: str, handler: Callable[[Event], None]) -> None:
        """Register a handler to be invoked for every event of `event_type`."""
        ...

    @abstractmethod
    def publish(self, event: Event) -> None:
        """Deliver an event to every currently subscribed handler for its type.

        Must continue operating normally when the event has no subscribers (FR-013).
        """
        ...
