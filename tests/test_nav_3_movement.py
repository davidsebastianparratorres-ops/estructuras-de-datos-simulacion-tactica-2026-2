"""Ground navigation 3/4 - GraphEController.update_ground_movements (ticks, multi-leg trips, arrival)

Line graph:  BASE --(walk 2, moto 1)-- A --(walk 3, moto 2)-- T1 (built tower)
  walking BASE->T1 takes 5 ticks (2 + 3);  by moto it takes 3 ticks (1 + 2).
"""
import pytest

from tests.helpers import (MOTO, WALK, base_vertex, build_graph_e, link_road, make_soldier, moving_ids,
                           nav_controller, present_at, reserved_ids, station, tick, tower_vertex,
                           transit_vertex)


def line_graph(n_soldiers=2):
    ge = build_graph_e([base_vertex(), transit_vertex("A"), tower_vertex("T1")])
    link_road(ge, "BASE", "A", 2, 1)
    link_road(ge, "A", "T1", 3, 2)
    ge.get_vertex_by_id("T1").build_tower()
    soldiers = [make_soldier(f"S{i + 1}") for i in range(n_soldiers)]
    station(ge, "BASE", soldiers)
    return ge, nav_controller(ge), soldiers


def send(c, soldiers, target, mode=WALK, origin="BASE"):
    c.request_ground_move(soldiers=soldiers, origin=origin, target=target, mode=mode)


# --------------------------------------------------------------------------- ticks
def test_update_without_moving_soldiers_returns_empty_list():
    ge, c, _ = line_graph()
    assert c.update_ground_movements(1.0) == []


def test_walker_stays_on_first_edge_until_its_time_is_over():
    ge, c, (s1, _) = line_graph()
    send(c, [s1], "T1")
    first_edge = s1.current_edge
    tick(c)
    assert s1.remaining_edge_time == 1.0
    assert s1.current_edge is first_edge and s1.route == ["BASE", "A", "T1"]


def test_walker_enters_second_edge_when_the_first_one_ends():
    ge, c, (s1, _) = line_graph()
    send(c, [s1], "T1")
    tick(c, 2)
    assert s1.route == ["A", "T1"]
    assert s1.current_edge.origin == "A" and s1.current_edge.destiny == "T1"
    assert s1.remaining_edge_time == 3.0
    assert s1.in_transit is True


def test_walker_arrives_after_the_sum_of_edge_times():
    ge, c, (s1, _) = line_graph()
    send(c, [s1], "T1")
    tick(c, 4)
    assert s1.in_transit is True                      # one tick short
    tick(c, 1)
    assert s1.in_transit is False
    assert present_at(ge, s1) == ["T1"]


def test_arrival_confirms_reservation_and_resets_travel_state():
    ge, c, (s1, _) = line_graph()
    send(c, [s1], "T1")
    tick(c, 5)
    t1 = ge.get_vertex_by_id("T1")
    assert [s.id for s in t1.soldiers] == ["S1"] and t1.reserved_soldiers == []
    assert s1.route == [] and s1.transport_mode is None and s1.current_edge is None
    assert s1.remaining_edge_time == 0.0
    assert moving_ids(c) == []


def test_moto_trip_uses_moto_times():
    ge, c, (s1, _) = line_graph()
    send(c, [s1], "T1", MOTO)
    tick(c, 2)
    assert s1.in_transit is True
    tick(c, 1)
    assert s1.in_transit is False and present_at(ge, s1) == ["T1"]


def test_two_soldiers_on_one_moto_arrive_together():
    ge, c, (s1, s2) = line_graph()
    send(c, [s1, s2], "T1", MOTO)
    tick(c, 3)
    assert sorted(s.id for s in ge.get_vertex_by_id("T1").soldiers) == ["S1", "S2"]
    assert ge.get_vertex_by_id("T1").reserved_soldiers == []
    assert moving_ids(c) == []


def test_arrival_at_a_non_tower_vertex_adds_soldier_to_that_vertex():
    ge, c, (s1, _) = line_graph()
    send(c, [s1], "A")
    tick(c, 2)
    assert present_at(ge, s1) == ["A"] and s1.in_transit is False and moving_ids(c) == []


def test_arrived_soldier_can_be_sent_again_from_its_new_position():
    ge, c, (s1, _) = line_graph()
    send(c, [s1], "A")
    tick(c, 2)
    send(c, [s1], "T1", WALK, origin="A")
    tick(c, 3)
    assert present_at(ge, s1) == ["T1"]


# --------------------------------------------------------------------------- clock granularity
def test_fractional_dt():
    ge, c, (s1, _) = line_graph()
    send(c, [s1], "T1")
    tick(c, 3, dt=0.5)
    assert s1.remaining_edge_time == 0.5 and s1.route == ["BASE", "A", "T1"]
    tick(c, 1, dt=0.5)
    assert s1.route == ["A", "T1"] and s1.remaining_edge_time == 3.0


def test_dt_equal_to_edge_time_crosses_in_one_update():
    ge, c, (s1, _) = line_graph()
    send(c, [s1], "T1")
    tick(c, 1, dt=2.0)
    assert s1.route == ["A", "T1"]


def test_independent_walkers_advance_independently():
    ge, c, (s1, s2) = line_graph()
    send(c, [s1], "A")
    tick(c, 1)
    send(c, [s2], "A")
    tick(c, 1)                       # S1 arrives now, S2 has 1 tick left
    assert present_at(ge, s1) == ["A"] and s2.in_transit
    tick(c, 1)
    assert present_at(ge, s2) == ["A"]


# --------------------------------------------------------------------------- invariants
def test_soldier_is_never_in_two_places_during_the_whole_trip():
    ge, c, (s1, _) = line_graph()
    send(c, [s1], "T1")
    for _ in range(7):
        in_vertices = len(present_at(ge, s1))
        in_motion = 1 if "S1" in moving_ids(c) else 0
        assert in_vertices + in_motion == 1, f"S1 in {in_vertices} vertices and moving={in_motion}"
        tick(c)


def test_soldier_in_transit_is_not_stationed_anywhere():
    ge, c, (s1, _) = line_graph()
    send(c, [s1], "T1")
    for _ in range(4):
        assert present_at(ge, s1) == []
        tick(c)


def test_reservation_is_held_until_arrival_and_tower_never_overbooked():
    ge, c, (s1, s2) = line_graph()
    t1 = ge.get_vertex_by_id("T1")
    send(c, [s1, s2], "T1", MOTO)
    for _ in range(2):
        assert reserved_ids(ge, "T1") == ["S1", "S2"] and t1.soldiers == []
        assert len(t1.soldiers) + len(t1.reserved_soldiers) <= 3
        tick(c)
    tick(c)
    assert len(t1.soldiers) + len(t1.reserved_soldiers) == 2


def test_update_after_everyone_arrived_changes_nothing():
    ge, c, (s1, _) = line_graph()
    send(c, [s1], "T1")
    tick(c, 5)
    assert tick(c, 3) == []
    assert present_at(ge, s1) == ["T1"]
