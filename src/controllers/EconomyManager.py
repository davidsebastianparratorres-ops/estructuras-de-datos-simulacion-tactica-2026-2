from __future__ import annotations

from typing import TYPE_CHECKING

from src.models.Soldier import Soldier
from src.models.TypeMachine import MACHINE_CATALOG, TypeMachine
from src.models.TypeSoldier import SOLDIER_CATALOG, TypeSoldier

if TYPE_CHECKING:
    from src.models.Base import Base
    from src.models.Scenery import Scenery


class EconomyManager:
    def __init__(self, scenery: "Scenery", base: "Base | None" = None):
        self.scenery = scenery
        self.base = base
        self.soldiers: list[Soldier] = []
        self._rewarded_machine_ids: set[str] = set()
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

        soldier = Soldier.from_catalog(self._next_soldier_id(), soldier_type)
        self.soldiers.append(soldier)

        if self.base is not None and soldier not in self.base.soldiers:
            self.base.soldiers.append(soldier)

        return soldier

    def reward(self, machine_id: str, machine_type: TypeMachine) -> int:
        if machine_id in self._rewarded_machine_ids:
            return 0

        cost_reward = int(MACHINE_CATALOG[machine_type]["reward"])
        self._rewarded_machine_ids.add(machine_id)
        self.scenery.credit_budget(cost_reward)

        return cost_reward 
        
        