from collections import defaultdict
from collections.abc import Callable

from uap.contracts.event_bus import EventBus as EventBusPort
from uap.events.event import Event


class InProcessEventBus(EventBusPort):
    """Synchronous, in-process publish/subscribe event bus.

    Delivers each published event to all currently subscribed handlers for
    its event type (FR-013), invoking them synchronously in subscription
    order. Publishing an event with no subscribers is a no-op.
    """

    def __init__(self) -> None:
        self._subscribers: dict[str, list[Callable[[Event], None]]] = defaultdict(list)

    def subscribe(self, event_type: str, handler: Callable[[Event], None]) -> None:
        """Register a handler to be invoked for every event of `event_type`."""
        self._subscribers[event_type].append(handler)

    def publish(self, event: Event) -> None:
        """Deliver `event` to every handler subscribed to its event type."""
        for handler in self._subscribers.get(event.event_type, []):
            handler(event)
