from dataclasses import dataclass, field
from typing import Optional
from src.models.VertexE import VertexE
from src.controllers.EconomyManager import EconomyManager
from src.models.Soldier import Soldier
#from src.models.Budget import Budget
from src.models.TypeSoldier import TypeSoldier

@dataclass
class Base(VertexE):
    soldiers: list[Soldier] = field(default_factory=list)
    economy_manager: Optional[object] = None
    
    
    def add_soldier(self, soldier_type: TypeSoldier)-> Soldier | None:
        
        if self.economy_manager is None:
            raise ValueError("La base no tiene un gestor de economía asignado.")
        
        
        # Pedimos al gestor de economía que valide, descuente y cree el soldado
        soldier_add = self.economy_manager.buy_soldier(soldier_type)
        if soldier_add is None:
            print("No tienes saldo suficiente para comprar este soldado.")
            return None
        
        self.soldiers.append(soldier_add)
        
        return soldier_add
    