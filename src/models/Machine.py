from dataclasses import dataclass
from src.models.TypeMachine import *



@dataclass
class Machine:
    machine_type: TypeMachine
    id:str
    max_resistance:int
    reward:int
    
    
    @classmethod 
    def from_catalog(cls, machine_type: TypeMachine) -> "Machine":
        
        specs = MACHINE_CATALOG[machine_type]
        return cls(
            resistance= int(specs["max_resistance"]),
            reward= int(specs["reward"])
        )