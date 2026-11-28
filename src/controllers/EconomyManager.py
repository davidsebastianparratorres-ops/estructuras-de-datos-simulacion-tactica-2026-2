from typing import List
from src.models import TypeMachine
from src.models import TypeSoldier
from src.models.Soldier import Soldier
from src.models.TypeMachine import MACHINE_CATALOG
from src.models.TypeSoldier import SOLDIER_CATALOG

class EconomyManager :
    
    def __init__(self, budget, base):
        self.budget = budget
        self.base = base
        #self._soldier_counter = 0
        self.soldiers: List[Soldier] = []
        self._rewarded_machine_ids: set[str] = set()
        
    def buy_soldier(self, soldier_type: TypeSoldier):
        
        #costo soldado = de mi catalogo y el tipo de soldado que me entra miremos su costo
        cost_soldier = int(SOLDIER_CATALOG[soldier_type]["cost"])
        #Verificamos que hay saldo suficiente sin dejar el presupuesto negativo
        if not self.budget.spend(cost_soldier):
            return None
        
        #Creamos el soldado desde el catalogo y lo guardamos en la lista
        soldier = Soldier.from_catalog(soldier_type)
        self.soldiers.append(soldier)
        
        return soldier
    
    def reward(self,machine_id: str, machine_type: TypeMachine) -> int:
        
        if machine_id in self._rewarded_machine_ids:
            return 0
        
        #Obtener el valor de recompensa segun la maquina que derrivo
        cost_reward = int (MACHINE_CATALOG[machine_type]["reward"])
        
        self._rewarded_machine_ids.add(machine_id)
        
        self.budget.add_reward(cost_reward)   
        
        return cost_reward 
        
        