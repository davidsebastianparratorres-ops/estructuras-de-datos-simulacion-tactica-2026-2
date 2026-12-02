from __future__ import annotations

import heapq
import math

from src.controllers.DangerController import DangerController
from src.models.Convoy import Convoy
from src.models.EdgeM import EdgeM
from src.models.GraphE import GraphE
from src.models.GraphM import GraphM
from src.models.Parameters import Parameters


class ConvoyNavigationController:
    @staticmethod
    def edge_weight_w_e(edge_m: EdgeM, graph_e: GraphE, graph_m: GraphM, params: Parameters) -> float:
        return DangerController.edge_weight_w_e(edge_m, graph_e, graph_m, params)

    @staticmethod
    def shortest_path_vertex_ids(
        start_id: str,
        goal_id: str,
        graph_m: GraphM,
        graph_e: GraphE,
        params: Parameters,
        forbidden_first_hop: str | None = None,
    ) -> list[str] | None:
        if start_id == goal_id:
            return [start_id]

        graph_m.get_vertex_by_id(start_id)
        graph_m.get_vertex_by_id(goal_id)

        distances: dict[str, float] = {start_id: 0.0}
        previous: dict[str, str | None] = {start_id: None}
        heap: list[tuple[float, str]] = [(0.0, start_id)]

        while heap:
            current_dist, current_id = heapq.heappop(heap)
            if current_dist > distances.get(current_id, math.inf):
                continue
            if current_id == goal_id:
                break

            current_vertex = graph_m.get_vertex_by_id(current_id)
            for edge in current_vertex.edges:
                neighbor_id = edge.destiny
                if current_id == start_id and forbidden_first_hop is not None and neighbor_id == forbidden_first_hop:
                    continue
                weight = DangerController.edge_weight_w_e(edge, graph_e, graph_m, params)
                new_dist = current_dist + weight
                known_dist = distances.get(neighbor_id, math.inf)
                if new_dist < known_dist or (
                    math.isclose(new_dist, known_dist) and ConvoyNavigationController._is_better_predecessor(
                        current_id, previous.get(neighbor_id)
                    )
                ):
                    distances[neighbor_id] = new_dist
                    previous[neighbor_id] = current_id
                    heapq.heappush(heap, (new_dist, neighbor_id))

        if goal_id not in distances:
            return None

        path: list[str] = []
        cursor: str | None = goal_id
        while cursor is not None:
            path.append(cursor)
            cursor = previous.get(cursor)
        path.reverse()
        return path

    @staticmethod
    def _is_better_predecessor(candidate: str, current: str | None) -> bool:
        if current is None:
            return True
        return candidate < current

    @staticmethod
    def choose_next_convoy_edge(current_vertex_id: str, graph_m: GraphM, graph_e: GraphE, params: Parameters, convoy: Convoy | None = None) -> EdgeM | None:
        """Reparto contract wrapper. Uses Convoy state when available."""
        if convoy is None:
            convoy = Convoy(current_vertex_id=current_vertex_id)
        else:
            convoy.current_vertex_id = current_vertex_id
        return ConvoyNavigationController.choose_next_edge(convoy, graph_m, graph_e, params)

    @staticmethod
    def choose_next_edge(
        convoy: Convoy,
        graph_m: GraphM,
        graph_e: GraphE,
        params: Parameters,
    ) -> EdgeM | None:
        if convoy.reached_exit or convoy.is_eliminated() or convoy.current_edge_id is not None:
            return None

        goal_id = graph_m.get_exit().id
        start_id = convoy.current_vertex_id
        if start_id == goal_id:
            return None

        path = ConvoyNavigationController.shortest_path_vertex_ids(
            start_id, goal_id, graph_m, graph_e, params
        )
        if path is None or len(path) < 2:
            return None

        first_hop = path[1]
        if convoy.previous_vertex_id is not None and first_hop == convoy.previous_vertex_id:
            alternative = ConvoyNavigationController.shortest_path_vertex_ids(
                start_id,
                goal_id,
                graph_m,
                graph_e,
                params,
                forbidden_first_hop=convoy.previous_vertex_id,
            )
            if alternative is not None and len(alternative) >= 2:
                path = alternative
                first_hop = path[1]

        return ConvoyNavigationController._select_edge_to_neighbor(start_id, first_hop, graph_m, graph_e, params)

    @staticmethod
    def _select_edge_to_neighbor(
        start_id: str,
        neighbor_id: str,
        graph_m: GraphM,
        graph_e: GraphE,
        params: Parameters,
    ) -> EdgeM | None:
        start_vertex = graph_m.get_vertex_by_id(start_id)
        candidates = [edge for edge in start_vertex.edges if edge.destiny == neighbor_id]
        if not candidates:
            return None
        return min(
            candidates,
            key=lambda edge: (
                DangerController.edge_weight_w_e(edge, graph_e, graph_m, params),
                edge.id,
            ),
        )
