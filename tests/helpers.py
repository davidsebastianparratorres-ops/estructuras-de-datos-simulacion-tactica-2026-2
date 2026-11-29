"""Builders shared by all tests.

This is the ONLY file that knows how the models are constructed. If a model's
constructor or attribute names differ from the assumptions below, fix them here
and every test keeps working.

Assumed attribute names (taken from the controllers you wrote):
  VertexE / Base / Tower : id, x_coord, y_coord, edges (list of Road)
  Road                   : id, destiny, walk_time, moto_time
  VertexM                : id, x_coord, y_coord, edges (list of EdgeM), is_entry, is_exit
  EdgeM                  : id, destiny, long, speed
"""
from dataclasses import fields, is_dataclass
from typing import List, Optional, Sequence, Tuple

from src.controllers.GraphEController import GraphEController
from src.controllers.GraphMController import GraphMController
from src.models.Base import Base
from src.models.EdgeM import EdgeM
from src.models.GraphE import GraphE
from src.models.GraphM import GraphM
from src.models.Road import Road
from src.models.Tower import Tower
from src.models.VertexE import VertexE
from src.models.VertexM import VertexM


def make(cls, **kw):
    """Instantiate `cls` with the kwargs it accepts; set the rest as attributes."""
    if is_dataclass(cls):
        names = {f.name for f in fields(cls) if f.init}
        obj = cls(**{k: v for k, v in kw.items() if k in names})
        for k, v in kw.items():
            if k not in names:
                setattr(obj, k, v)
        return obj
    return cls(**kw)


# ----------------------------------------------------------------- GE builders
def base_vertex(id: str = "BASE", x: float = 0.0, y: float = 0.0):
    return make(Base, id=id, x_coord=x, y_coord=y)


def transit_vertex(id: str, x: float = 0.0, y: float = 0.0):
    return make(VertexE, id=id, x_coord=x, y_coord=y)


def tower_vertex(id: str, x: float = 0.0, y: float = 0.0, radius: float = 0.0, height: float = 0.0):
    return make(Tower, id=id, x_coord=x, y_coord=y, surveillance_radius=radius, height=height)


def link_e(graph_e: GraphE, a: str, b: str, walk_time: float, moto_time: Optional[float] = None,
           edge_id: Optional[str] = None) -> None:
    """Add an undirected road: the same Road id is stored in both endpoints."""
    moto = walk_time / 2 if moto_time is None else moto_time
    eid = edge_id or f"{a}-{b}"
    graph_e.get_vertex_by_id(a).edges.append(
        make(Road, id=eid, origin=a, destiny=b, walk_time=walk_time, moto_time=moto))
    graph_e.get_vertex_by_id(b).edges.append(
        make(Road, id=eid, origin=b, destiny=a, walk_time=walk_time, moto_time=moto))


def build_graph_e(vertices: Sequence, roads: Sequence[Tuple] = ()) -> GraphE:
    """roads: (a, b, walk_time) or (a, b, walk_time, moto_time)."""
    graph = GraphE(vertex=list(vertices))
    for road in roads:
        a, b, walk = road[0], road[1], road[2]
        moto = road[3] if len(road) > 3 else None
        link_e(graph, a, b, walk, moto)
    return graph


# ----------------------------------------------------------------- GM builders
def build_graph_m(vertices: Sequence[Tuple[str, float, float]],
                  corridors: Sequence[Tuple[str, str, str, float, float]],
                  entry: Optional[str] = None, exit: Optional[str] = None) -> GraphM:
    """vertices: (id, x, y); corridors: (edge_id, a, b, long, speed).

    Each corridor is stored in both endpoints with the SAME edge id.
    """
    by_id = {}
    for vid, x, y in vertices:
        by_id[vid] = make(VertexM, id=vid, x_coord=x, y_coord=y,
                          is_entry=(vid == entry), is_exit=(vid == exit))
    for eid, a, b, length, speed in corridors:
        by_id[a].edges.append(make(EdgeM, id=eid, origin=a, destiny=b, long=length, speed=speed))
        by_id[b].edges.append(make(EdgeM, id=eid, origin=b, destiny=a, long=length, speed=speed))
    return GraphM(vertex=list(by_id.values()))


def controllers(graph_e: GraphE, graph_m: GraphM) -> Tuple[GraphEController, GraphMController]:
    gm_ctrl = GraphMController(graph_m=graph_m)
    ge_ctrl = GraphEController(graph_e=graph_e, graph_m_controller=gm_ctrl, moving_soldiers=[])
    return ge_ctrl, gm_ctrl


def mst_as_pairs(mst: List[Tuple[str, str, float]]):
    """Orientation-independent view of the MST: {frozenset({u, v}): cost}."""
    return {frozenset((u, v)): c for u, v, c in mst}


def line_graph_m_three_corridors() -> GraphM:
    """Three disjoint corridors on y=0, midpoints at x=5, 25, 45 and lengths 10, 20, 30."""
    return build_graph_m(
        vertices=[("P0", 0, 0), ("P1", 10, 0), ("P2", 20, 0), ("P3", 30, 0), ("P4", 40, 0), ("P5", 50, 0)],
        corridors=[("e1", "P0", "P1", 10.0, 1.0), ("e2", "P2", "P3", 20.0, 1.0), ("e3", "P4", "P5", 30.0, 1.0)],
    )


# ------------------------------------------------------------ JSON scenario builders
import copy
import json

from src.models.TypeMachine import TypeMachine


def scenario_dict() -> dict:
    """A small VALID scenario in the schema ScenarioLoader expects.

    Deliberate choices to expose orientation bugs:
      * G_E: BASE is the LAST vertex; R1 and R2 have destiny == BASE (edge object lives in BASE.edges too).
      * G_M: OUT is the FIRST vertex; C2 has destiny == OUT.
    Expected T_E: BASE-T1 (2), T1-T2 (3), BASE-H (4).
    """
    return {
        "parameters": {"inicial_budget": 1000, "max_towers_k": 2, "d0_time_reference": 10.0,
                       "alpha_danger": 1.0, "beta_height": 0.1, "bridge_rebuild_time": 30.0},
        "graph_e": {
            "vertices": [
                {"id": "T1", "type": "tower_candidate", "x": 5, "y": 1, "surveillance_radius": 6, "height": 2},
                {"id": "T2", "type": "tower_candidate", "x": 15, "y": 1, "surveillance_radius": 6, "height": 2},
                {"id": "H", "type": "heliport", "x": 1, "y": 5},
                {"id": "BASE", "type": "base", "x": 1, "y": 1},
            ],
            "edges": [
                {"id": "R1", "type": "road", "origin": "T1", "destiny": "BASE", "walk_time": 2, "moto_time": 1},
                {"id": "BR1", "type": "bridge", "origin": "T1", "destiny": "T2", "walk_time": 3, "moto_time": 1.5,
                 "max_resistence": 3},
                {"id": "R2", "type": "road", "origin": "H", "destiny": "BASE", "walk_time": 4, "moto_time": 2},
            ],
        },
        "graph_m": {
            "vertices": [
                {"id": "OUT", "x": 20, "y": 0, "is_exit": True},
                {"id": "M1", "x": 10, "y": 0},
                {"id": "IN", "x": 0, "y": 0, "is_entry": True},
            ],
            "edges": [
                {"id": "C1", "origin": "IN", "destiny": "M1", "length": 10, "speed": 1},
                {"id": "C2", "origin": "M1", "destiny": "OUT", "length": 10, "speed": 2},
            ],
        },
        "convoy": {TypeMachine.TANK.value: 1, TypeMachine.TRUCK.value: 2, TypeMachine.ROBOT_SOLDIER.value: 1},
    }


def write_scenario(tmp_path, data: dict, name: str = "scenario.json") -> str:
    path = tmp_path / name
    path.write_text(json.dumps(data), encoding="utf-8")
    return str(path)


def load_scenario(tmp_path, mutate=None):
    """Write (optionally mutated) scenario_dict() to tmp_path and load it with the real ScenarioLoader."""
    from src.controllers.ScenarioLoader import ScenarioLoader
    data = scenario_dict()
    if mutate:
        mutate(data)
    return ScenarioLoader.load_from_file(write_scenario(tmp_path, data))


# ================================================================ ground-navigation helpers
from src.models.Bridge import Bridge
from src.models.Soldier import Soldier
from src.models.TransportMode import TransportMode

WALK = TransportMode.WALK
MOTO = TransportMode.MOTO


def make_soldier(id: str, **kw):
    """Soldier with dummy combat stats. Travel-state fields keep the model's own defaults."""
    data = dict(cost=100, type="infantry", damage=10, frecuency=1.0)
    data.update(kw)
    return make(Soldier, id=id, **data)


def station(graph_e: GraphE, vertex_id: str, soldiers: Sequence) -> None:
    """Place soldiers at a vertex (as if they had arrived there)."""
    graph_e.get_vertex_by_id(vertex_id).soldiers.extend(soldiers)


def link_road(graph_e: GraphE, a: str, b: str, walk_time, moto_time, edge_id: Optional[str] = None):
    """Undirected Road stored as one mirrored edge per endpoint (same id), like ScenarioLoader does.

    walk_time / moto_time may be None: that transport mode is NOT allowed on the edge.
    Returns (edge_stored_at_a, edge_stored_at_b).
    """
    eid = edge_id or f"{a}-{b}"
    at_a = make(Road, id=eid, origin=a, destiny=b, walk_time=walk_time, moto_time=moto_time)
    at_b = make(Road, id=eid, origin=b, destiny=a, walk_time=walk_time, moto_time=moto_time)
    graph_e.get_vertex_by_id(a).edges.append(at_a)
    graph_e.get_vertex_by_id(b).edges.append(at_b)
    return at_a, at_b


def link_bridge(graph_e: GraphE, a: str, b: str, walk_time, moto_time, max_resistence: int = 3,
                currenly_resistence: Optional[int] = None, aviable: bool = True,
                edge_id: Optional[str] = None):
    """Undirected Bridge, one mirrored copy per endpoint (same id). Returns (copy_at_a, copy_at_b)."""
    eid = edge_id or f"{a}-{b}"
    current = max_resistence if currenly_resistence is None else currenly_resistence

    def build(o, d):
        return make(Bridge, id=eid, origin=o, destiny=d, walk_time=walk_time, moto_time=moto_time,
                    max_resistence=max_resistence, currenly_resistence=current, aviable=aviable)

    at_a, at_b = build(a, b), build(b, a)
    graph_e.get_vertex_by_id(a).edges.append(at_a)
    graph_e.get_vertex_by_id(b).edges.append(at_b)
    return at_a, at_b


def bridge_copies(graph_e: GraphE, edge_id: str) -> List:
    return [e for v in graph_e.vertex for e in v.edges if isinstance(e, Bridge) and e.id == edge_id]


def collapse_bridge(graph_e: GraphE, edge_id: str) -> None:
    """Simulates the dynamic-bridges module destroying a bridge (all its copies)."""
    for b in bridge_copies(graph_e, edge_id):
        b.currenly_resistence = 0
        b.aviable = False


def rebuild_bridge(graph_e: GraphE, edge_id: str) -> None:
    """Simulates the dynamic-bridges module finishing a reconstruction (all its copies)."""
    for b in bridge_copies(graph_e, edge_id):
        b.currenly_resistence = b.max_resistence
        b.aviable = True


def nav_controller(graph_e: GraphE) -> GraphEController:
    """GraphEController with an empty maze and an empty moving_soldiers list."""
    return controllers(graph_e, build_graph_m([], []))[0]


def tick(ctrl: GraphEController, n: int = 1, dt: float = 1.0) -> List:
    """Run n logical-clock updates; returns every bridge reported as collapsed."""
    collapsed: List = []
    for _ in range(n):
        collapsed.extend(ctrl.update_ground_movements(dt) or [])
    return collapsed


def notify_connectivity(ctrl: GraphEController) -> None:
    """Calls the connectivity hook. Your code spells it `on_conectivity_changed`; PDF/notes say
    `on_connectivity_changed`. Both names are accepted here."""
    hook = getattr(ctrl, "on_connectivity_changed", None) or getattr(ctrl, "on_conectivity_changed")
    hook()


def present_at(graph_e: GraphE, soldier) -> List[str]:
    """Ids of the vertices whose `soldiers` list contains this soldier (compared by id, not by value)."""
    return [v.id for v in graph_e.vertex if any(s.id == soldier.id for s in v.soldiers)]


def moving_ids(ctrl: GraphEController) -> List[str]:
    return [s.id for s in ctrl.moving_soldiers]


def reserved_ids(graph_e: GraphE, tower_id: str) -> List[str]:
    return [s.id for s in graph_e.get_vertex_by_id(tower_id).reserved_soldiers]


def snapshot(graph_e: GraphE, ctrl: GraphEController, soldiers: Sequence) -> dict:
    """Everything a rejected request must leave untouched."""
    return {
        "vertices": {v.id: ([s.id for s in v.soldiers], [s.id for s in getattr(v, "reserved_soldiers", [])])
                     for v in graph_e.vertex},
        "moving": moving_ids(ctrl),
        "soldiers": {s.id: (s.in_transit, tuple(s.route), s.transport_mode, s.current_edge,
                            s.remaining_edge_time) for s in soldiers},
    }