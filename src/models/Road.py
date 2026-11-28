from dataclasses import dataclass
from src.models.Edge import Edge
from src.models.TransportMode import TransportMode

@dataclass
class Road(Edge):
    walk_time:float
    moto_time:float
    
    def get_walk_time(self):
        
        return self.walk_time
    
    def get_travel_time(self, mode:TransportMode):
        
        if mode==TransportMode.WALK:
            return self.walk_time
        elif mode==TransportMode.MOTO:
            return self.moto_time
        else:
            raise ValueError(f"Invalid transport mode: {mode}")