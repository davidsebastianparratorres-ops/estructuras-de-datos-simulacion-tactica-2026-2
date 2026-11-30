from dataclasses import dataclass

from src.models.TypeSoldier import SOLDIER_CATALOG, TypeSoldier


@dataclass
class Soldier:
    id: str
    cost: int
    type: TypeSoldier
    damage: int
    range_base: int
    frequency: float
    in_transit: bool = False

    @classmethod
    def from_catalog(cls, soldier_id: str, soldier_type: TypeSoldier) -> "Soldier":
        # Build a Soldier instance from base catalog stats.
        specs = SOLDIER_CATALOG[soldier_type]
        return cls(
            id=soldier_id,
            cost=int(specs["cost"]),
            type=soldier_type,
            damage=int(specs["damage"]),
            range_base=int(specs["range_base"]),
            frequency=float(specs["frequency"]),
        )
        
        
    def damage_time(self) -> float:
        return self.damage * self.frequency