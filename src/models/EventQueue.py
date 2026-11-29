
import heapq


class EventQueue:

    def __init__(self):
        self.events = []
        self.next_id = 0

    def schedule(self, event_time: float, event_type: str, data=None) -> None:
        heapq.heappush(
            self.events,
            (event_time, self.next_id, event_type, data)
        )
        self.next_id += 1

    def pop_ready(self, current_time: float) -> list:
        ready = []

        while self.events and self.events[0][0] <= current_time:
            ready.append(heapq.heappop(self.events))

        return ready
