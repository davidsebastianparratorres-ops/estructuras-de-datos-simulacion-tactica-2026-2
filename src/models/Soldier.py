from dataclasses import dataclass

from src.models.TypeSoldier import SOLDIER_CATALOG, TypeSoldier


@dataclass
class Soldier:
    id: str
    cost: int
    soldier_type: TypeSoldier
    damage: int
    base_scope: int
    frecuency: float
    in_transit: bool = False

    @classmethod
    def from_catalog(cls, soldier_id: str, soldier_type: TypeSoldier) -> "Soldier":
        # Build a Soldier instance from base catalog stats.
        specs = SOLDIER_CATALOG[soldier_type]
        return cls(
            id=soldier_id,
            cost=int(specs["cost"]),
            soldier_type=soldier_type,
            damage=int(specs["damage"]),
            base_scope=int(specs["base_scope"]),
            frecuency=float(specs["frecuency"]),
        )
