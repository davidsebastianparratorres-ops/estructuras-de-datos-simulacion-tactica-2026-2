
from src.models.Event import Event
from src.models.EventType import EventType


class EventQueue:
    def __init__(self) -> None:
        self.events: list[Event] = []
        self.next_id: int = 0

    def schedule(
        self,
        event_time: float,
        event_type: EventType,
        data: object = None
    ) -> None:
        """Insert an event in chronological order."""

        event: Event = Event(
            event_time,
            self.next_id,
            event_type,
            data
        )

        self.next_id += 1

        index: int = 0

        while (
            index < len(self.events)
            and self.events[index].event_time <= event_time
        ):
            index += 1

        self.events.insert(index, event)

    def pop_ready(self, current_time: float) -> list[Event]:
        """Remove and return events ready to be processed."""

        count: int = 0

        while (
            count < len(self.events)
            and self.events[count].event_time <= current_time
        ):
            count += 1

        ready: list[Event] = self.events[:count]

        del self.events[:count]

        return ready
