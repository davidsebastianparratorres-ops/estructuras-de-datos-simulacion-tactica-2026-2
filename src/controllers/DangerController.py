from __future__ import annotations

import math
from typing import Iterable

from src.models.EdgeM import EdgeM
from src.models.GraphE import GraphE
from src.models.GraphM import GraphM
from src.models.Parameters import Parameters
from src.models.Soldier import Soldier
from src.models.Tower import Tower


class DangerController:
    """Dynamic danger calculation for G_M edges.

    PDF notation:
    - t(e) = l(e) / v(e)
    - Ref = Rbase * (1 + beta * z)
    - D(q) = sum(ds * fs) for eligible soldiers reaching q
    - P(e) = avg(D(q_start), D(q_mid), D(q_end)) * t(e)
    - w(e) = t(e) + alpha * P(e)
    """

    def __init__(self, graph_e: GraphE, graph_m: GraphM, params: Parameters):
        self.graph_e = graph_e
        self.graph_m = graph_m
        self.params = params

    def calculate_edge_danger(self, edge_m: EdgeM) -> float:
        """P(e) for the injected dynamic context."""
        return self.edge_danger_P_e(edge_m, self.graph_e, self.graph_m, self.params)

    def calculate_edge_weight_w_e(self, edge_m: EdgeM) -> float:
        """w(e) for the injected dynamic context."""
        return self.edge_weight_w_e(edge_m, self.graph_e, self.graph_m, self.params)

    @staticmethod
    def calculate_edge_danger_with_context(
        edge_m: EdgeM, graph_e: GraphE, graph_m: GraphM, params: Parameters
    ) -> float:
        """Explicit-context compatibility alias for P(e)."""
        return DangerController.edge_danger_P_e(edge_m, graph_e, graph_m, params)

    @staticmethod
    def travel_time_t_e(edge_m: EdgeM) -> float:
        """Calculate t(e): corridor travel time."""
        if edge_m.long <= 0 or edge_m.speed <= 0:
            raise ValueError("EdgeM length and speed must be positive.")
        return edge_m.long / edge_m.speed

    @staticmethod
    def edge_points_q(
        edge_m: EdgeM, graph_m: GraphM
    ) -> tuple[tuple[float, float], tuple[float, float], tuple[float, float]]:
        """Return q_start, q_mid, q_end coordinates for an EdgeM."""
        origin = graph_m.get_vertex_by_id(edge_m.origin)
        destiny = graph_m.get_vertex_by_id(edge_m.destiny)
        q_start = (origin.x_coord, origin.y_coord)
        q_end = (destiny.x_coord, destiny.y_coord)
        q_mid = (
            (origin.x_coord + destiny.x_coord) / 2.0,
            (origin.y_coord + destiny.y_coord) / 2.0,
        )
        return q_start, q_mid, q_end

    @staticmethod
    def effective_range_Ref(soldier: Soldier, tower: Tower, beta_height: float) -> float:
        """Calculate Ref: soldier effective range from tower height."""
        if beta_height < 0:
            raise ValueError("beta_height must be non-negative.")
        return soldier.range_base * (1 + beta_height * tower.height)

    @staticmethod
    def _eligible_towers(graph_e: GraphE) -> Iterable[Tower]:
        for vertex in graph_e.vertex:
            if isinstance(vertex, Tower) and vertex.is_built:
                yield vertex

    @staticmethod
    def _eligible_soldiers(tower: Tower) -> Iterable[Soldier]:
        for soldier in tower.soldiers:
            if not soldier.in_transit:
                yield soldier

    @staticmethod
    def damage_at_point_D_q(q: tuple[float, float], graph_e: GraphE, beta_height: float) -> float:
        """Calculate D(q): estimated damage rate at point q."""
        q_x, q_y = q
        damage_q = 0.0
        for tower in DangerController._eligible_towers(graph_e):
            for soldier in DangerController._eligible_soldiers(tower):
                ref = DangerController.effective_range_Ref(soldier, tower, beta_height)
                distance = math.hypot(tower.x_coord - q_x, tower.y_coord - q_y)
                if distance <= ref:
                    # Each eligible soldier contributes once in estimation; artillery is not multiplied by machines.
                    damage_q += soldier.damage_time()
        return damage_q

    @staticmethod
    def edge_danger_P_e(edge_m: EdgeM, graph_e: GraphE, graph_m: GraphM, params: Parameters) -> float:
        """Calculate P(e): average D(q) over start/mid/end multiplied by t(e)."""
        t_e = DangerController.travel_time_t_e(edge_m)
        q_start, q_mid, q_end = DangerController.edge_points_q(edge_m, graph_m)
        d_start = DangerController.damage_at_point_D_q(q_start, graph_e, params.beta_height)
        d_mid = DangerController.damage_at_point_D_q(q_mid, graph_e, params.beta_height)
        d_end = DangerController.damage_at_point_D_q(q_end, graph_e, params.beta_height)
        return ((d_start + d_mid + d_end) / 3.0) * t_e

    @staticmethod
    def edge_weight_w_e(edge_m: EdgeM, graph_e: GraphE, graph_m: GraphM, params: Parameters) -> float:
        """Calculate w(e): travel time plus danger penalty."""
        if params.alpha_danger < 0:
            raise ValueError("alpha_danger must be non-negative.")
        t_e = DangerController.travel_time_t_e(edge_m)
        p_e = DangerController.edge_danger_P_e(edge_m, graph_e, graph_m, params)
        return t_e + params.alpha_danger * p_e
