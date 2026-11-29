from dataclasses import dataclass,field
from typing import List
from src.models.Soldier import Soldier
from src.models.VertexE import VertexE

@dataclass
class Tower(VertexE):
    surveillance_radius: float = 0.0  
    height: float = 0.0               
    is_built: bool = False
    reserved_soldiers: List[Soldier] = field(default_factory=list)
    
    def build_tower(self):
        self.is_built = True

    def has_capacity(self,count:int=1)->bool:
        
        return(len(self.soldiers)+len(self.reserved_soldiers)+count)<=3
    
    def reserve_soldiers(self,soldiers:List[Soldier])->None:
        
        if not self.has_capacity(len(soldiers)):
            raise ValueError(f'Tower {self.id} has not capacity for {len(soldiers)} soldier(s).')
        
        for s in soldiers:
            self.reserved_soldiers.append(s)

    def confirm_arrival(self, soldiers:List[Soldier])->None:
        
        for s in soldiers:
            if s not in self.reserved_soldiers:
                raise ValueError(f"Soldier '{s.id}' has no active reservation in Tower '{self.id}'.")
            
            self.reserved_soldiers.remove(s)
            self.soldiers.append(s)
            
    def release_reservation(self, soldiers: List[Soldier]) -> None:
        for s in soldiers:
            if s in self.reserved_soldiers:
                self.reserved_soldiers.remove(s) 
            