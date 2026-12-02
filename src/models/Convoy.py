from __future__ import annotations

from dataclasses import dataclass, field

from src.models.Machine import Machine


@dataclass
class Convoy:
    machines: list[Machine] = field(default_factory=list)
    current_vertex_id: str = ""
    previous_vertex_id: str | None = None
    current_edge_id: str | None = None
    edge_progress: float = 0.0
    reached_exit: bool = False
    blocked: bool = False

    def living_machines(self) -> list[Machine]:
        return [machine for machine in self.machines if machine.is_alive]

    def living_count(self) -> int:
        return len(self.living_machines())

    def is_eliminated(self) -> bool:
        return self.living_count() == 0
