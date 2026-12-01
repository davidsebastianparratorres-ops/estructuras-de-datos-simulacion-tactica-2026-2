from __future__ import annotations

import math
from typing import Callable, Iterable

from src.models.GraphE import GraphE
from src.models.Machine import Machine
from src.models.Parameters import Parameters
from src.models.Soldier import Soldier
from src.models.Tower import Tower
from src.models.TypeMachine import TypeMachine
from src.models.TypeSoldier import TypeSoldier


class CombatController:
    def __init__(
        self,
        graph_e: GraphE,
        params: Parameters,
        reward_callback: Callable[[str, TypeMachine], int],
        targets_provider: Callable[[], Iterable[Machine]] | None = None,
        target_position_provider: Callable[[Machine], tuple[float, float] | None] | None = None,
    ):
        self.graph_e = graph_e
        self.params = params
        self.reward_callback = reward_callback
        self.targets_provider = targets_provider or (lambda: [])
        self.target_position_provider = target_position_provider or (lambda _m: None)
        self._attack_progress: dict[str, float] = {}

    def _eligible_towers(self) -> Iterable[Tower]:
        for vertex in self.graph_e.vertex:
            if isinstance(vertex, Tower) and vertex.is_built:
                yield vertex

    def _eligible_soldiers(self, tower: Tower) -> Iterable[Soldier]:
        for soldier in tower.soldiers:
            if not soldier.in_transit:
                yield soldier

    @staticmethod
    def _effective_range_Ref(soldier: Soldier, tower: Tower, beta_height: float) -> float:
        return soldier.range_base * (1 + beta_height * tower.height)

    def _targets_in_range(self, tower: Tower, soldier: Soldier) -> list[Machine]:
        ref = self._effective_range_Ref(soldier, tower, self.params.beta_height)
        targets: list[Machine] = []
        for machine in self.targets_provider():
            if not machine.is_alive:
                continue
            position = self.target_position_provider(machine)
            if position is None:
                continue
            distance = math.hypot(tower.x_coord - position[0], tower.y_coord - position[1])
            if distance <= ref:
                targets.append(machine)
        return targets

    @staticmethod
    def _select_priority_target(targets: list[Machine]) -> Machine | None:
        if not targets:
            return None
        return min(targets, key=lambda m: (m.current_resistance, m.id))

    def _attack(self, soldier: Soldier, targets: list[Machine]) -> None:
        if soldier.type == TypeSoldier.ARTILLERY:
            selected = list(targets)
        else:
            target = self._select_priority_target(targets)
            selected = [target] if target is not None else []

        for machine in selected:
            if not machine.is_alive:
                continue
            died = machine.receive_damage(soldier.damage)
            if died:
                self.reward_callback(machine.id, machine.type)

    def resolve_combat_tick(self, _current_time: int) -> None:
        for tower in self._eligible_towers():
            for soldier in self._eligible_soldiers(tower):
                if soldier.frequency <= 0 or soldier.damage <= 0:
                    continue
                progress = self._attack_progress.get(soldier.id, 0.0) + soldier.frequency
                attacks = int(progress)
                self._attack_progress[soldier.id] = progress - attacks
                for _ in range(attacks):
                    targets = self._targets_in_range(tower, soldier)
                    if not targets:
                        continue
                    self._attack(soldier, targets)
