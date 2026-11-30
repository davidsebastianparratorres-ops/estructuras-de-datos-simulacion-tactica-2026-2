
from dataclasses import dataclass
from src.models.EventType import EventType


@dataclass
class Event:
    event_time: float
    event_id: int
    event_type: EventType
    data: object = None
