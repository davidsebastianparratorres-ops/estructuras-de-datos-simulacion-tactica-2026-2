from enum import Enum

class TypeSoldier(str, Enum):
    
    INFANTRY = "infantry"
    SNIPER = "sniper"
    ARTILLERY = "artillery"


SOLDIER_CATALOG: dict[TypeSoldier, dict[str,int | float]] = {
    TypeSoldier.INFANTRY: {"cost": 100, "damage": 10, "base_scope" : 5, "frecuency": 1},
    TypeSoldier.SNIPER: {"cost": 300, "damage": 50, "base_scope" : 20, "frecuency": 0.5},
    TypeSoldier.ARTILLERY: {"cost": 500, "damage": 100, "base_scope" : 15, "frecuency": 0.2}
}