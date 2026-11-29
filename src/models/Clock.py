
from dataclasses import dataclass


@dataclass
class Clock:

    current_time: int = 0

    def tick(self) -> int:
        self.current_time += 1
        return self.current_time

    def reset(self) -> None:
        self.current_time = 0
