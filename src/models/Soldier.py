
from dataclasses import dataclass, field
from typing import List, Optional
from src.models.TransportMode import TransportMode
from src.models.Road import Road
@dataclass
class Soldier:
    id: str
    cost: float
    type: str
    damage: float
    frecuency: float
    in_transit: bool = False
    
