from src.models.GraphE import GraphE
from src.controllers.GraphMController import GraphMController
from src.models.Tower import Tower
from src.models.TransportMode import TransportMode
from src.models.Bridge import Bridge
from src.models.Soldier import Soldier
from src.models.VertexE import VertexE
from src.models.Road import Road
from typing import List, Tuple, Dict


class GraphEController:

    
    def __init__(
        self,
        graph_e: GraphE,
        graph_m_controller: GraphMController,
        moving_soldiers: List[Soldier],
    ):

        self.graph_e = graph_e
        self.graph_m_controller = graph_m_controller
        self.moving_soldiers = moving_soldiers if moving_soldiers is not None else []
        self.next_motorcycle_id = 0
    


    def build_mst_prim(self) -> List[Tuple[str, str, float]]:
        """Builds the Minimum Spanning Tree (T_E) returning a list of (origin, destiny, cost)."""
        mst_edges: List[Tuple[str, str, float]] = []
        base = self.graph_e.get_base()
        visited = [base.id]
        start = base.lower_cost_destiny(visited)

        if start is None:
            return mst_edges

        mst_edges.append(start)
        visited.append(start[1])

        while len(visited) < len(self.graph_e.vertex):

            lower = None

            for v_id in visited:
                candidate = self.graph_e.get_vertex_by_id(v_id).lower_cost_destiny(
                    visited
                )
                if candidate is not None:
                    if (
                        lower is None
                        or candidate[2] < lower[2]
                        or (candidate[2] == lower[2] and candidate[1] < lower[1])
                    ):  # desempate lexicografico

                        lower = candidate

            if lower is None:
                break  # no nay mas componentes conexas desde la base
            visited.append(lower[1])
            mst_edges.append(lower)

        return mst_edges

    def select_towers(
        self, K: int, d0: float, mst: List[Tuple[str, str, float]]
    ) -> List[Tower]:

        d_t: Dict[str, float] = {}  # diccionario de los d_t de cada torre
        remaining: List[Tower] = []

        for v in self.graph_e.vertex:
            if isinstance(v, Tower):
                d = self.calculate_d_t_p(v, mst)
                if d is not None:
                    d_t[v.id] = d
                    remaining.append(v)

        covered_ids: List[str] = []
        chosen: List[Tower] = []

        while len(chosen) < K and remaining:
            best = None
            for tower in remaining:
                c_p, new_ids = self.graph_m_controller.calculete_c_p(tower, covered_ids)
                if c_p <= 0:
                    continue
                s_p = c_p / (1 + d_t[tower.id] / d0)
                candidate = (s_p, d_t[tower.id], tower.id)
                if best is None or candidate[0] > best[0][0]:
                    best = (candidate, tower, new_ids)
                elif best[0][0] == candidate[0]:
                    if candidate[1] < best[0][1]:
                        best = (candidate, tower, new_ids)
                    elif best[0][1] == candidate[1] and candidate[2] < best[0][2]:
                        best = (candidate, tower, new_ids)

            if best is None:
                break  # no hay torres para cubrir los corredores

            _, tower, new_ids = best
            for i in new_ids:
                if i not in covered_ids:
                    covered_ids.append(i)

            chosen.append(tower)
            remaining.remove(tower)

        return chosen

    def calculate_d_t_p(self, tower: Tower, mst: List[Tuple[str, str, float]]) -> float:

        adj: Dict[str, List[Tuple[str, float]]] = (
            {}
        )  # lista de adyacencias bidireccional en base al mst vertice: [(destino1, costo1),...]
        for u, v, cost in mst:
            adj.setdefault(u, []).append((v, cost))
            adj.setdefault(v, []).append((u, cost))

        base_id = self.graph_e.get_base().id
        queue: List[Tuple[str, float]] = [(base_id, 0.0)]  # (base_id,d_t_p_actual)
        visited = [base_id]
        while queue:
            current, current_dist = queue.pop(0)
            for neighbor, edge_cost in adj.get(current, []):
                if neighbor == tower.id:
                    return current_dist + edge_cost
                if neighbor not in visited:
                    visited.append(neighbor)
                    queue.append((neighbor, current_dist + edge_cost))

        return None  # No existe la torre en el mst conectado a la base

    def build_towers(self, towers: List[Tower]) -> None:

        for tower in towers:
            vertex = self.graph_e.get_vertex_by_id(tower.id)
            if isinstance(vertex, Tower):
                vertex.build_tower()

    def request_ground_move(
        self, soldiers: List[Soldier], origin: str, target: str, mode: TransportMode
    ):
        # verificar si es movimiento valido
        # valida que existen los vertices, la funcion devuelve ValueError si no los encuentra
        v_origin = self.graph_e.get_vertex_by_id(origin)
        v_target = self.graph_e.get_vertex_by_id(target)

        if origin == target:
            raise ValueError("Origin and target must be different vertices.")
        if len(soldiers) == 0:
            raise ValueError("At least one soldier is required.")
        if len({s.id for s in soldiers}) != len(soldiers):
            raise ValueError("The same soldier cannot be listed twice.")
        if mode == TransportMode.WALK and len(soldiers) != 1:
            raise ValueError(
                "Mode of transport not compatible; only a soldier can travel on foot."
            )
        elif mode == TransportMode.MOTO and len(soldiers) > 2:
            raise ValueError(
                "Transport mode not supported; a maximum of two soldiers can travel by motorcycle."
            )

        if isinstance(v_target, Tower):
            if not v_target.is_built:
                raise ValueError(f"Target tower '{v_target.id}' is not built yet.")
            if not v_target.has_capacity(len(soldiers)):
                raise ValueError(
                    f"Target tower '{v_target.id}' has no capacity for {len(soldiers)} soldier(s)."
                )

        for s in soldiers:
            if s.in_transit:
                raise ValueError(f"The soldier {s.id} is in transit")
            if s not in v_origin.soldiers:
                raise ValueError(
                    f"The soldier {s.id} is not at the origin vertex {v_origin.id}."
                )

        path = self.dijkstra_path_move(origin, target, mode)
        if path is None:
            raise ValueError(
                f"No valid path found from '{origin}' to '{target}' using mode '{mode.value}'."
            )

        # despues de que todo pase

        v_origin.remove_soldiers(soldiers)
        if isinstance(v_target, Tower):
            v_target.reserve_soldiers(soldiers)

        
        first_edge = self._get_edge_between(v_origin, path[1], mode)
        first_edge_time = first_edge.get_travel_time(mode)

        # Los pasajeros de una misma solicitud comparten motocicleta.
        motorcycle_id = None
        if mode == TransportMode.MOTO:
            motorcycle_id = self.next_motorcycle_id
            self.next_motorcycle_id += 1

        for s in soldiers:
            s.motorcycle_id = motorcycle_id
            s.in_transit = True
            s.route = list(path)
            s.transport_mode = mode
            s.current_edge = first_edge
            s.remaining_edge_time = first_edge_time

            self.moving_soldiers.append(s)


    def dijkstra_path_move(self, origin: str, target: str, mode: TransportMode) -> List:

        distance = {}
        visited = []
        vertices = self.graph_e.vertex
        for v in vertices:
            distance[v.id] = (float("inf"), None)

        distance[origin] = (0.0, None)

        while len(visited) < len(vertices):
            lower_time = float("inf")
            lower_id = None

            for v_id, cost in distance.items():
                if v_id not in visited:
                    if lower_time > cost[0]:
                        lower_time = cost[0]
                        lower_id = v_id

            if lower_id is None or distance[target][0] <= lower_time:
                break

            visited.append(lower_id)

            current = self.graph_e.get_vertex_by_id(lower_id)

            for edge in current.edges:
                # validaciones de ruta
                if (
                    mode == TransportMode.WALK and edge.walk_time is None
                ):  # un camino puede tener invalido que se pueda ir en moto o a pie por el enunciado seccion 3
                    continue
                elif mode == TransportMode.MOTO and edge.moto_time is None:
                    continue

                if isinstance(edge, Bridge) and (
                    edge.currenly_resistence <= 0 or not edge.aviable
                ):
                    continue

                destiny = edge.destiny
                cost = edge.get_travel_time(mode)
                new_time = lower_time + cost
                if new_time < distance[destiny][0] or (
                    new_time == distance[destiny][0]
                    and distance[destiny] is not None
                    and lower_id < distance[destiny][1]
                ):
                    distance[destiny] = (new_time, lower_id)

        if distance[target][0] == float("inf"):
            return None

        path = []
        curr_id = target

        while curr_id is not None:
            path.append(curr_id)
            curr_id = distance[curr_id][1]

        path.reverse()
        return path

    def _get_edge_between(
        self, vertex: VertexE, next_id: str, mode: TransportMode
    ) -> Road:
        best_edge: Road = None
        best_time = float("inf")

        for edge in vertex.edges:
            if edge.destiny != next_id:
                continue

            if mode == TransportMode.WALK and (
                edge.walk_time is None or edge.walk_time <= 0
            ):
                continue
            elif mode == TransportMode.MOTO and (
                edge.moto_time is None or edge.moto_time <= 0
            ):
                continue

            if isinstance(edge, Bridge) and (
                edge.currenly_resistence <= 0 or not edge.aviable
            ):
                continue

            travel_time = edge.get_travel_time(mode)
            if travel_time < best_time:
                best_time = travel_time
                best_edge = edge

        if best_edge is None:
            raise ValueError(
                f"No available edge from '{vertex.id}' to '{next_id}' for mode '{mode.value}'."
            )

        return best_edge

    def _get_bridge_copies(self, bridge: Bridge) -> List[Bridge]:
        """Find both directions of the same bridge."""
        copies = []

        for vertex_id in (bridge.origin, bridge.destiny):
            vertex = self.graph_e.get_vertex_by_id(vertex_id)

            for edge in vertex.edges:
                if isinstance(edge, Bridge) and edge.id == bridge.id:
                    copies.append(edge)

        return copies

    def _degrade_bridge(self, bridge: Bridge) -> bool:
        
        """Reduce bridge resistance and report a collapse."""
        if bridge.currenly_resistence <= 0 or not bridge.aviable:
            return False

        resistance = bridge.currenly_resistence - 1

        for edge in self._get_bridge_copies(bridge):
            edge.currenly_resistence = resistance
            edge.aviable = resistance > 0

        return resistance == 0


    def register_bridge_crossing(self, bridge: Bridge) -> bool:
        """Register one completed motorcycle crossing."""
        return self._degrade_bridge(bridge)

    
    def rebuild_bridge(self, bridge: Bridge) -> None:
        """Restore both directions of a collapsed bridge."""
        for edge in self._get_bridge_copies(bridge):
            edge.currenly_resistence = edge.max_resistence
            edge.aviable = True

    
    def update_ground_movements(self, dt: float = 1.0) -> List[Bridge]:
        """Update ground movements and register bridge wear."""

        collapsed_bridges: List[Bridge] = []
        finished_soldiers = []
        registered_crossings = set()

        # Finish current crossings before starting new ones.
        for s in list(self.moving_soldiers):
            if s.current_edge is None:
                continue

            s.remaining_edge_time -= dt

            if s.remaining_edge_time > 0:
                continue

            finished_soldiers.append(s)
            finished_edge = s.current_edge

            if (
                isinstance(finished_edge, Bridge)
                and s.transport_mode == TransportMode.MOTO
            ):
                motorcycle_id = s.motorcycle_id

                if motorcycle_id is None:
                    motorcycle_id = s.id

                crossing = (motorcycle_id, finished_edge.id)

                if crossing not in registered_crossings:
                    registered_crossings.add(crossing)

                    if self.register_bridge_crossing(finished_edge):
                        collapsed_bridges.append(finished_edge)

        # Continue routes using the updated bridge states.
        for s in finished_soldiers:

            # Avanza al siguiente vertice de su ruta.
            s.route.pop(0)
            current_vertex = self.graph_e.get_vertex_by_id(s.route[0])

            # Llego al destino final.
            if len(s.route) == 1:
                if isinstance(current_vertex, Tower):
                    current_vertex.confirm_arrival([s])
                else:
                    current_vertex.soldiers.append(s)

                s.in_transit = False
                s.route = []
                s.transport_mode = None
                s.motorcycle_id = None
                s.current_edge = None
                s.remaining_edge_time = 0.0
                self.moving_soldiers.remove(s)
                continue

            # Busca el siguiente tramo de la ruta.
            next_id = s.route[1]

            try:
                next_edge = self._get_edge_between(
                    current_vertex, next_id, s.transport_mode
                )
                s.current_edge = next_edge
                s.remaining_edge_time = next_edge.get_travel_time(
                    s.transport_mode
                )

            except ValueError:
                # Si el puente colapso, intenta buscar otra ruta.
                new_path = self.dijkstra_path_move(
                    current_vertex.id, s.route[-1], s.transport_mode
                )

                if new_path is not None:
                    s.route = new_path
                    next_edge = self._get_edge_between(
                        current_vertex, new_path[1], s.transport_mode
                    )
                    s.current_edge = next_edge
                    s.remaining_edge_time = next_edge.get_travel_time(
                        s.transport_mode
                    )
                else:
                    # Espera hasta que se restablezca la conectividad.
                    s.current_edge = None
                    s.remaining_edge_time = 0.0

        return collapsed_bridges


    def on_connectivity_changed(self) -> None:

        for s in self.moving_soldiers:
            if s.current_edge is None:  # Estaba detenido esperando
                new_path = self.dijkstra_path_move(
                    s.route[0], s.route[-1], s.transport_mode
                )
                if new_path is not None:
                    s.route = new_path
                    current_v = self.graph_e.get_vertex_by_id(s.route[0])
                    next_edge = self._get_edge_between(
                        current_v, new_path[1], s.transport_mode
                    )
                    s.current_edge = next_edge
                    s.remaining_edge_time = next_edge.get_travel_time(s.transport_mode)
                continue
            # tramo en curso
            if len(s.route) > 2:
                # si la ruta del soldado es 2 significa que solo le queda un tramo, por lo tanto que sea mayor a dos indica
                # que le queda mas de un tramo todavia, el cual puede ser afectado por el cambio de conectividad de un puente
                next_node_id = s.route[1]
                new_path = self.dijkstra_path_move(
                    next_node_id, s.route[-1], s.transport_mode
                )
                if new_path is not None:
                    s.route = [s.route[0]] + new_path
                else:
                    # sigue con el tramo en el que estaba y se queda esperando en next_nodo_id porque no tiene conectividad hasta el target
                    s.route = [s.route[0], next_node_id, s.route[-1]]
