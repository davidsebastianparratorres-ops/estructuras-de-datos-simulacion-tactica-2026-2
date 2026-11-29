
from dataclasses import dataclass, field
from math import hypot, isfinite
from src.models.VertexE import VertexE


@dataclass
class Helicopter:
    id: str
    capacity: int
    availability: bool
    speed: float
    max_uses: int
    cost: float
    uses_consumed: int = field(default=0, init=False)

    def __post_init__(self) -> None:

        if type(self.capacity) is not int or not 1 <= self.capacity <= 4:
            raise ValueError("Helicopter capacity must be between 1 and 4.")

        if not isfinite(self.speed) or self.speed <= 0:
            raise ValueError("Helicopter speed must be positive and finite.")

        if type(self.max_uses) is not int or self.max_uses < 0:
            raise ValueError("Helicopter max uses must be a non-negative integer.")

        if not isfinite(self.cost) or self.cost < 0:
            raise ValueError("Helicopter cost must be non-negative and finite.")

    def can_start_operation(self, passenger_count: int) -> bool:
        """Check availability, remaining uses and passenger capacity."""

        return (
            self.availability
            and self.uses_consumed < self.max_uses
            and 1 <= passenger_count <= self.capacity
        )

    def flight_duration(self, origin: VertexE, target: VertexE) -> float:
        """Calculate flight time using Euclidean distance."""

        distance: float = hypot(
            target.x_coord - origin.x_coord,
            target.y_coord - origin.y_coord
        )

        return distance / self.speed

    def start_operation(self, passenger_count: int) -> None:

        if not self.can_start_operation(passenger_count):
            raise ValueError("Helicopter operation is not available.")

        self.availability = False
        self.uses_consumed += 1

    def finish_operation(self) -> None:
        self.availability = True
