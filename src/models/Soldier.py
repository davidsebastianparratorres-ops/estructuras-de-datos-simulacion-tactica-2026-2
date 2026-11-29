
from dataclasses import dataclass

@dataclass
class Soldier:
    id: str
    cost: float
    type: str
    damage: float
    frecuency: float
    in_transit: bool = False
    
