from __future__ import annotations

from typing import TYPE_CHECKING

from src.models.Machine import Machine
from src.models.Soldier import Soldier
from src.models.TypeSoldier import SOLDIER_CATALOG, TypeSoldier

if TYPE_CHECKING:
    from src.models.Scenery import Scenery


class EconomyManager:
    def __init__(self, scenery: "Scenery"):
        self.scenery = scenery
        self._soldier_counter = 0

    @property
    def available_budget(self) -> float:
        return self.scenery.available_budget

    def _next_soldier_id(self) -> str:
        self._soldier_counter += 1
        return f"soldier_{self._soldier_counter}"

    def buy_soldier(self, soldier_type: TypeSoldier) -> Soldier | None:
        cost_soldier = int(SOLDIER_CATALOG[soldier_type]["cost"])
        if self.scenery.available_budget < cost_soldier:
            return None

        self.scenery.spend_budget(cost_soldier)

        return Soldier.from_catalog(self._next_soldier_id(), soldier_type)

    def reward(self, machine: Machine) -> int:
        if machine.reward_claimed:
            return 0

        machine.reward_claimed = True
        self.scenery.credit_budget(machine.reward)

        return machine.reward 
        
        