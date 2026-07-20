from uap.events.event import Event
from uap.events.event_bus import InProcessEventBus


def test_publish_delivers_event_to_subscribed_handler() -> None:
    bus = InProcessEventBus()
    received: list[Event] = []

    bus.subscribe("test.started", received.append)
    event = Event(event_type="test.started", payload={"name": "login"})
    bus.publish(event)

    assert received == [event]


def test_publish_delivers_event_to_all_subscribed_handlers() -> None:
    bus = InProcessEventBus()
    first_received: list[Event] = []
    second_received: list[Event] = []

    bus.subscribe("test.started", first_received.append)
    bus.subscribe("test.started", second_received.append)
    event = Event(event_type="test.started")
    bus.publish(event)

    assert first_received == [event]
    assert second_received == [event]


def test_publish_with_no_subscribers_does_not_raise() -> None:
    bus = InProcessEventBus()

    bus.publish(Event(event_type="test.started"))


def test_handlers_only_receive_events_for_their_subscribed_type() -> None:
    bus = InProcessEventBus()
    received: list[Event] = []

    bus.subscribe("test.started", received.append)
    bus.publish(Event(event_type="test.finished"))

    assert received == []


def test_event_carries_originating_execution() -> None:
    bus = InProcessEventBus()
    received: list[Event] = []

    bus.subscribe("test.started", received.append)
    bus.publish(Event(event_type="test.started", originating_execution="run-123"))

    assert received[0].originating_execution == "run-123"
