from dataclasses import dataclass
from src.models import TypeSoldier
from src.models.TypeSoldier import SOLDIER_CATALOG

@dataclass
class Soldier:
    cost: int
    soldier_type: TypeSoldier
    damage: int
    base_scope: int
    frecuency: float
    
  
    @classmethod
    def from_catalog(cls, soldier_type: TypeSoldier) -> "Soldier":
        # Build a Soldier instance from base catalog stats
        specs = SOLDIER_CATALOG[soldier_type]
        return cls(
            cost=int(specs["cost"]),
            soldier_type=soldier_type,
            damage=int(specs["damage"]),
            base_scope=int(specs["base_scope"]),
            frecuency=float(specs["frecuency"]),
        )
        
        
    def damage_time(self) -> float :
        damage_time = self.damage * self.frecuency
        return damage_time