from src.controllers.GraphEController import GraphEController
from src.controllers.GraphMController import GraphMController
from src.controllers.ScenarioLoader import ScenarioLoader
from math import hypot, isfinite
from src.models.Clock import Clock
from src.models.EventQueue import EventQueue
from src.models.Bridge import Bridge
from src.models.Scenery import Scenery
from src.models.Helicopter import Helicopter
from src.models.Soldier import Soldier
from src.models.VertexE import VertexE
from src.models.Base import Base
from src.models.Heliport import Heliport
from src.models.Tower import Tower


class ScenarioController:

    def __init__(self) -> None:
        self.scenario: Scenery | None = None
        self.graph_e_controller: GraphEController | None = None
        self.graph_m_controller: GraphMController | None = None
        self.mst_edges: list[tuple[str, str, float]] = []
        self.clock: Clock = Clock()
        self.event_queue: EventQueue = EventQueue()
        self.available_repair_workers: int = 0
        self.waiting_bridges: list[Bridge] = []

    def initialize_scenario(self, json_path: str) -> None:
        # 1. Solo parsea e instancia los modelos
        self.scenario = ScenarioLoader.load_from_file(json_path)
        self.clock.reset()
        self.event_queue = EventQueue()
        self.available_repair_workers = self.scenario.parameters.repair_workers_total
        self.waiting_bridges.clear()

        # 2. Inicializa los controladores de cada grafo

        self.graph_m_controller = GraphMController(graph_m=self.scenario.graph_m)

        self.graph_e_controller = GraphEController(
            graph_e=self.scenario.graph_e,
            graph_m_controller=self.graph_m_controller,
            moving_soldiers=[],
        )

        # 3. Ejecuta la preparación inicial del mapa
        entry_id = self.scenario.graph_m.get_entry().id
        exit_id = self.scenario.graph_m.get_exit().id

        if not self.graph_m_controller.dfs_has_path(entry_id, exit_id):
            raise ValueError(
                f"Invalid scenario: no path exists between '{entry_id}' and '{exit_id}"
            )

        self.mst_edges = self.graph_e_controller.build_mst_prim()
        parameters = self.scenario.parameters
        towers_selected = self.graph_e_controller.select_towers(
            parameters.max_towers_k, parameters.d0_time_reference, self.mst_edges
        )

        self.graph_e_controller.build_towers(towers_selected)

    def _start_pending_repairs(self) -> None:
        """Assign available workers to waiting bridges."""

        parameters = self.scenario.parameters
        required = parameters.bridge_rebuild_workers

        while self.waiting_bridges and self.available_repair_workers >= required:
            bridge = self.waiting_bridges.pop(0)
            self.available_repair_workers -= required

            rebuild_time = self.clock.current_time + parameters.bridge_rebuild_time

            self.event_queue.schedule(rebuild_time, "bridge_rebuild", bridge)

    def register_bridge_crossing(self, bridge: Bridge) -> bool:
        """Register an external completed motorcycle crossing."""

        collapsed = self.graph_e_controller.register_bridge_crossing(bridge)

        if collapsed:
            self.waiting_bridges.append(bridge)
            self._start_pending_repairs()
            self.graph_e_controller.on_connectivity_changed()

        return collapsed

    
    def update_ground_and_bridges(self) -> None:
        """Update ground movements and scheduled events."""

        collapsed: list[Bridge] = (
            self.graph_e_controller.update_ground_movements(1.0)
        )

        # David: estos puentes ya perdieron resistencia
        # en el controlador de desplazamientos terrestres.
        self.waiting_bridges.extend(collapsed)

        connectivity_changed: bool = bool(collapsed)

        if self._process_scheduled_events():
            connectivity_changed = True

        self._start_pending_repairs()

        if connectivity_changed:
            # David: reutilizamos el recalculo de rutas.
            self.graph_e_controller.on_connectivity_changed()


    def _is_valid_flight_vertex(self, vertex: VertexE) -> bool:
        """Check if a vertex supports helicopter operations."""

        if isinstance(vertex, Tower):
            return vertex.is_built

        return isinstance(vertex, (Base, Heliport))

    def _validate_helicopter_flight(
        self, helicopter: Helicopter, soldiers: list[Soldier], origin: str, target: str
    ) -> tuple[VertexE, VertexE]:
        """Validate a helicopter flight without modifying the state."""

        if self.scenario is None:
            raise ValueError("No se ha inicializado un escenario.")

        if not any(h is helicopter for h in self.scenario.helicopters):
            raise ValueError("El helicóptero no pertenece al escenario.")

        if not helicopter.can_start_operation(len(soldiers)):
            raise ValueError("El helicóptero no está disponible para esta operación.")

        if origin == target:
            raise ValueError("El origen y el destino deben ser diferentes.")

        if len({s.id for s in soldiers}) != len(soldiers):
            raise ValueError("No se puede seleccionar al mismo soldado dos veces.")

        v_origin: VertexE = self.scenario.graph_e.get_vertex_by_id(origin)
        v_target: VertexE = self.scenario.graph_e.get_vertex_by_id(target)

        if not self._is_valid_flight_vertex(v_origin):
            raise ValueError("El origen del vuelo no es válido.")

        if not self._is_valid_flight_vertex(v_target):
            raise ValueError("El destino del vuelo no es válido.")

        for soldier in soldiers:
            if soldier.in_transit:
                raise ValueError(f"El soldado {soldier.id} está en tránsito.")

            if not any(soldier is present for present in v_origin.soldiers):
                raise ValueError(
                    f"El soldado {soldier.id} no se encuentra en el origen."
                )

        return v_origin, v_target

    
    def _reserve_helicopter_arrival(
        self, target: VertexE, soldiers: list[Soldier]
    ) -> list[Soldier]:
        """Reserve available seats for the next helicopter arrival."""

        if not isinstance(target, Tower):
            return list(soldiers)

        count: int = len(soldiers)

        while count > 0 and not target.has_capacity(count):
            count -= 1

        reserved: list[Soldier] = soldiers[:count]

        # Reutilizamos las reservas de Tower para
        # evitar sobreocupaciones con otros desplazamientos.
        if reserved:
            target.reserve_soldiers(reserved)

        return reserved

    def _next_helicopter_target(self, origin: VertexE) -> VertexE:
        """Find the nearest built tower with free capacity."""

        if self.scenario is None:
            raise ValueError("No se ha inicializado un escenario.")

        candidates: list[Tower] = []

        for vertex in self.scenario.graph_e.vertex:
            if (
                isinstance(vertex, Tower)
                and vertex.is_built
                and vertex.id != origin.id
                and vertex.has_capacity()
            ):
                candidates.append(vertex)

        if not candidates:
            return self.scenario.graph_e.get_base()

        return min(
            candidates,
            key=lambda tower: (
                hypot(
                    tower.x_coord - origin.x_coord,
                    tower.y_coord - origin.y_coord
                ),
                tower.id
            )
        )
    
    def _schedule_helicopter_leg(
        self,
        helicopter: Helicopter,
        soldiers: list[Soldier],
        origin: VertexE,
        target: VertexE
    ) -> None:
        """Reserve seats and schedule the next flight arrival."""

        reserved: list[Soldier] = self._reserve_helicopter_arrival(
            target, soldiers
        )

        arrival_time: float = (
            self.clock.current_time
            + helicopter.flight_duration(origin, target)
        )

        self.event_queue.schedule(
            arrival_time,
            "helicopter_arrival",
            (helicopter, target, list(soldiers), reserved)
        )


    def _complete_helicopter_arrival(
        self,
        helicopter: Helicopter,
        target: VertexE,
        soldiers: list[Soldier],
        reserved: list[Soldier]
    ) -> None:
        """Unload passengers and continue the operation if needed."""

        remaining: list[Soldier] = soldiers[len(reserved):]

        if isinstance(target, Tower):

            # David: reutilizamos la confirmacion de reservas de Tower.
            target.confirm_arrival(reserved)

            extra: list[Soldier] = self._reserve_helicopter_arrival(
                target, remaining
            )

            target.confirm_arrival(extra)

            arrived: list[Soldier] = reserved + extra
            remaining = remaining[len(extra):]

        else:
            arrived = soldiers
            target.soldiers.extend(arrived)
            remaining = []

        for soldier in arrived:
            soldier.in_transit = False

        if remaining:
            next_target: VertexE = self._next_helicopter_target(target)

            self._schedule_helicopter_leg(
                helicopter, remaining, target, next_target
            )
        else:
            helicopter.finish_operation()

    def _process_scheduled_events(self) -> bool:
        """Process ready events and report changes in connectivity."""

        connectivity_changed: bool = False

        ready: list = self.event_queue.pop_ready(
            self.clock.current_time
        )

        while ready:

            for _, _, event_type, data in ready:

                if event_type == "bridge_rebuild":
                    self.graph_e_controller.rebuild_bridge(data)

                    self.available_repair_workers += (
                        self.scenario.parameters.bridge_rebuild_workers
                    )

                    connectivity_changed = True

                elif event_type == "helicopter_arrival":
                    self._complete_helicopter_arrival(*data)

                else:
                    raise ValueError(
                        f"Tipo de evento desconocido: {event_type}"
                    )

            ready = self.event_queue.pop_ready(
                self.clock.current_time
            )

        return connectivity_changed


    def request_helicopter_flight(
        self,
        helicopter: Helicopter,
        soldiers: list[Soldier],
        origin: str,
        target: str
    ) -> None:
        """Authorize and start a helicopter transport operation."""

        if self.scenario is None:
            raise ValueError("No se ha inicializado un escenario.")

        v_origin, v_target = self._validate_helicopter_flight(
            helicopter, soldiers, origin, target
        )

        if self.scenario.available_budget < helicopter.cost:
            raise ValueError(
                "Presupuesto insuficiente para autorizar el vuelo."
            )

        duration: float = helicopter.flight_duration(
            v_origin, v_target
        )

        if not isfinite(duration):
            raise ValueError("La duración del vuelo debe ser finita.")

        passengers: list[Soldier] = list(soldiers)

        # Integrante 2: las compras y recompensas deben
        # utilizar este mismo presupuesto compartido.
        self.scenario.available_budget -= helicopter.cost

        helicopter.start_operation(len(passengers))

        v_origin.remove_soldiers(passengers)

        for soldier in passengers:
            soldier.in_transit = True

        self._schedule_helicopter_leg(
            helicopter, passengers, v_origin, v_target
        )

