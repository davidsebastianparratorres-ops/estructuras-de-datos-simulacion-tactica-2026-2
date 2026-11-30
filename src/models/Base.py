from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Optional

from src.models.Soldier import Soldier
from src.models.TypeSoldier import TypeSoldier
from src.models.VertexE import VertexE

if TYPE_CHECKING:
    from src.controllers.EconomyManagerController import EconomyManager


@dataclass
class Base(VertexE):
    soldiers: list[Soldier] = field(default_factory=list)
    economy_manager: Optional["EconomyManager"] = None

    def add_soldier(self, soldier_type: TypeSoldier) -> Soldier | None:
        if self.economy_manager is None:
            raise ValueError("La base no tiene un gestor de economía asignado.")

        # EconomyManager owns budget validation, spending and soldier creation.
        soldier_add = self.economy_manager.buy_soldier(soldier_type)
        if soldier_add is None:
            return None

        if soldier_add not in self.soldiers:
            self.soldiers.append(soldier_add)

        return soldier_add
    