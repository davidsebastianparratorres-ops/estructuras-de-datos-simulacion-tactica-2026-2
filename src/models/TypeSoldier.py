from enum import Enum


class TypeSoldier(str, Enum):

    INFANTRY = "infantry"
    SNIPER = "sniper"
    ARTILLERY = "artillery"

SOLDIER_CATALOG: dict[TypeSoldier, dict[str, int | float]] = {
    TypeSoldier.INFANTRY: {"cost": 100, "damage": 10, "range_base": 5, "frequency": 1},
    TypeSoldier.SNIPER: {"cost": 300, "damage": 50, "range_base": 20, "frequency": 0.5},
    TypeSoldier.ARTILLERY: {"cost": 500, "damage": 100, "range_base": 15, "frequency": 0.2},
}