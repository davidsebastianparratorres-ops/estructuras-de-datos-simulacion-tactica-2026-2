import math
from typing import List, Tuple

from src.controllers.DangerController import DangerController
from src.models.EdgeM import EdgeM
from src.models.GraphE import GraphE
from src.models.GraphM import GraphM
from src.models.Parameters import Parameters
from src.models.Tower import Tower


class GraphMController:
    
    def __init__(self, graph_m=GraphM):
        self.graph_m = graph_m
        
    def dfs_has_path(self,start_id: str, end_id: str)->bool:
        start=self.graph_m.get_vertex_by_id(start_id)
        end=self.graph_m.get_vertex_by_id(end_id)
        visited=[start.id]
        stack=[start]
        
        while(stack):
            
            currenly=stack.pop() #objeto vertice M
            for neighbor in currenly.edges: #neighbor objeto arista con destiny:str
                if neighbor.destiny not in visited:
                    visited.append(neighbor.destiny) 
                    stack.append(self.graph_m.get_vertex_by_id(neighbor.destiny))
                    if neighbor.destiny==end.id:
                        return True
                
        return False
    
    def calculete_c_p(
        self,
        tower:Tower,
        covered_corridors_ids=List[str]
        ) -> Tuple[float,List[str]]:
        
        seen = set(covered_corridors_ids or [])
        new_covered_ids:List[str] = []
        c_p=0.0
        for origin_v in self.graph_m.vertex:
            for edge in origin_v.edges:
                if edge.id in seen:
                    continue
                seen.add(edge.id)
                destiny=self.graph_m.get_vertex_by_id(edge.destiny)
                mid_x=(destiny.x_coord+origin_v.x_coord)/2.0 #obtener punto medio horizontal de cada arista
                mid_y = (destiny.y_coord + origin_v.y_coord) / 2.0
                    
                if math.hypot(tower.x_coord - mid_x, tower.y_coord - mid_y) <= tower.surveillance_radius:
                    c_p+=edge.long
                    new_covered_ids.append(edge.id)                       
        return c_p,new_covered_ids

    def calculate_edge_danger_p_e(
        self, edge_m: EdgeM, graph_e: GraphE, params: Parameters
    ) -> float:
        """P(e): dynamic danger potential for an EdgeM."""
        return DangerController.edge_danger_P_e(edge_m, graph_e, self.graph_m, params)

    def calculate_edge_weight_w_e(
        self, edge_m: EdgeM, graph_e: GraphE, params: Parameters
    ) -> float:
        """w(e): t(e) + alpha * P(e), ready for reactive convoy navigation."""
        return DangerController.edge_weight_w_e(edge_m, graph_e, self.graph_m, params)

    def calculate_edge_danger(
        self, edge_m: EdgeM, graph_e: GraphE, params: Parameters
    ) -> float:
        """Simple reparto contract wrapper using controller context."""
        return DangerController(graph_e, self.graph_m, params).calculate_edge_danger(edge_m)
    
    