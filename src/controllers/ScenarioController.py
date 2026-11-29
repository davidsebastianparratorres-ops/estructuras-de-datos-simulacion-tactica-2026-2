from src.controllers.GraphEController import GraphEController
from src.controllers.GraphMController import GraphMController
from src.controllers.ScenarioLoader import ScenarioLoader
from src.models.Clock import Clock
from src.models.EventQueue import EventQueue
from src.models.Bridge import Bridge
from src.models.Scenery import Scenery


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

        while (
            self.waiting_bridges
            and self.available_repair_workers >= required
        ):
            bridge = self.waiting_bridges.pop(0)
            self.available_repair_workers -= required

            rebuild_time = (
                self.clock.current_time
                + parameters.bridge_rebuild_time
            )

            self.event_queue.schedule(
                rebuild_time, "bridge_rebuild", bridge
            )


    def register_bridge_crossing(self, bridge: Bridge) -> bool:
        """Register an external completed motorcycle crossing."""

        collapsed = self.graph_e_controller.register_bridge_crossing(
            bridge
        )

        if collapsed:
            self.waiting_bridges.append(bridge)
            self._start_pending_repairs()
            self.graph_e_controller.on_connectivity_changed()

        return collapsed


    
    def update_ground_and_bridges(self) -> None:
        """Update ground movements and scheduled bridge repairs."""

        current_time = self.clock.current_time

        collapsed = self.graph_e_controller.update_ground_movements(1.0)

        # David: estos puentes ya perdieron resistencia
        # en el controlador de desplazamientos terrestres.
        self.waiting_bridges.extend(collapsed)

        connectivity_changed = bool(collapsed)

        for _, _, event_type, bridge in self.event_queue.pop_ready(current_time):

            if event_type == "bridge_rebuild":
                self.graph_e_controller.rebuild_bridge(bridge)

                self.available_repair_workers += (
                    self.scenario.parameters.bridge_rebuild_workers
                )

                connectivity_changed = True
            else:
                raise ValueError(f"Unknown event type: {event_type}")

        self._start_pending_repairs()

        if connectivity_changed:
            # David: reutilizamos el recalculo de rutas y
            # reactivamos los desplazamientos detenidos.
            self.graph_e_controller.on_connectivity_changed()

