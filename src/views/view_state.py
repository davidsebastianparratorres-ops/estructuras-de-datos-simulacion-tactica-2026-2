from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ViewState:
    current_time: int = 0
    available_budget: float = 0.0
    reserved_budget: float = 0.0
    result: str | None = None

    parameters: dict[str, Any] = field(default_factory=dict)
    mst_edges: list[tuple[str, str, float]] = field(default_factory=list)

    vertices: list[dict[str, Any]] = field(default_factory=list)
    roads: list[dict[str, Any]] = field(default_factory=list)
    bridges: list[dict[str, Any]] = field(default_factory=list)
    towers: list[dict[str, Any]] = field(default_factory=list)

    vertices_m: list[dict[str, Any]] = field(default_factory=list)
    edges_m: list[dict[str, Any]] = field(default_factory=list)

    helicopters: list[dict[str, Any]] = field(default_factory=list)
    moving_soldiers: list[dict[str, Any]] = field(default_factory=list)
    flights: list[dict[str, Any]] = field(default_factory=list)

    available_repair_workers: int = 0
    waiting_bridges: list[str] = field(default_factory=list)
    convoy: dict[str, Any] | None = None
    event_log: list[dict[str, Any]] = field(default_factory=list)

    # Extra metrics computed from snapshot for panels & result overlay
    convoy_machines: list[dict[str, Any]] = field(default_factory=list)
    edge_weights_m: dict[str, float] = field(default_factory=dict)
    total_soldiers_purchased: int = 0
    total_rewards_earned: int = 0
    bridges_collapsed_count: int = 0
    flights_completed_count: int = 0

    @classmethod
    def empty(cls) -> ViewState:
        return cls()

    @classmethod
    def from_snapshot(
        cls,
        raw: dict[str, Any],
        extra: dict[str, Any] | None = None,
    ) -> ViewState:
        extra = extra or {}
        return cls(
            current_time=int(raw.get("current_time", 0)),
            available_budget=float(raw.get("available_budget", 0.0)),
            reserved_budget=float(extra.get("reserved_budget", 0.0)),
            result=raw.get("result"),
            parameters=dict(raw.get("parameters", {})),
            mst_edges=list(raw.get("mst_edges", [])),
            vertices=list(raw.get("vertices", [])),
            roads=list(raw.get("roads", [])),
            bridges=list(raw.get("bridges", [])),
            towers=list(raw.get("towers", [])),
            vertices_m=list(raw.get("vertices_m", [])),
            edges_m=list(raw.get("edges_m", [])),
            helicopters=list(raw.get("helicopters", [])),
            moving_soldiers=list(raw.get("moving_soldiers", [])),
            flights=list(raw.get("flights", [])),
            available_repair_workers=int(raw.get("available_repair_workers", 0)),
            waiting_bridges=list(raw.get("waiting_bridges", [])),
            convoy=dict(raw["convoy"]) if raw.get("convoy") is not None else None,
            event_log=list(raw.get("event_log", [])),
            convoy_machines=list(extra.get("convoy_machines", [])),
            edge_weights_m=dict(extra.get("edge_weights_m", {})),
            total_soldiers_purchased=int(extra.get("total_soldiers_purchased", 0)),
            total_rewards_earned=int(extra.get("total_rewards_earned", 0)),
            bridges_collapsed_count=int(extra.get("bridges_collapsed_count", 0)),
            flights_completed_count=int(extra.get("flights_completed_count", 0)),
        )

    def get_vertex_e(self, vertex_id: str) -> dict[str, Any] | None:
        for v in self.vertices:
            if v["id"] == vertex_id:
                return v
        return None

    def get_vertex_m(self, vertex_id: str) -> dict[str, Any] | None:
        for v in self.vertices_m:
            if v["id"] == vertex_id:
                return v
        return None

    def get_tower(self, tower_id: str) -> dict[str, Any] | None:
        for t in self.towers:
            if t["id"] == tower_id:
                return t
        return None