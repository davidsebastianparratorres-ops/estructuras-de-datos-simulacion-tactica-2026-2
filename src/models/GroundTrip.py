from dataclasses import dataclass
from typing import List, Optional
from src.models.Soldier import Soldier
from src.models.TransportMode import TransportMode
from src.models.Road import Road


@dataclass
class GroundTrip:
    soldiers: List[Soldier]
    route: List[str]
    transport_mode: TransportMode
    current_edge: Optional[Road]
    remaining_edge_time: float