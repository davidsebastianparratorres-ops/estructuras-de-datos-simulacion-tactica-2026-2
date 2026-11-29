from dataclasses import dataclass,field
from typing import List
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
    route: List[str]=field(default_factory=list)
    transport_mode: TransportMode
    current_edge: Road
    remaining_edge_time: float = 0.0