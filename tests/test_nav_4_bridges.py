"""Ground navigation 4/4 - bridge wear, crossings in progress and re-routing

The dynamic-bridges module belongs to another team member. The tests simulate it:
  * wear after a motorcycle crossing -> conftest.py stand-in for GraphEController._degrade_bridge
  * destruction / reconstruction     -> helpers.collapse_bridge / helpers.rebuild_bridge
  * the connectivity hook is called by the tests (notify_connectivity) right after those changes.
"""
import pytest

from tests.helpers import (MOTO, WALK, base_vertex, bridge_copies, build_graph_e, collapse_bridge,
                           link_bridge, link_road, make_soldier, moving_ids, nav_controller,
                           notify_connectivity, present_at, rebuild_bridge, reserved_ids, station, tick,
                           tower_vertex, transit_vertex)


def send(c, soldiers, target, mode=WALK, origin="BASE"):
    c.request_ground_move(soldiers=soldiers, origin=origin, target=target, mode=mode)


def res(ge, edge_id="BR", side="A"):
    """Resistance of the bridge copy stored at the vertex the motorcycle crosses FROM (default "A")."""
    return {b.currenly_resistence for b in bridge_copies(ge, edge_id) if b.origin == side}


def res_all_copies(ge, edge_id="BR"):
    return {b.currenly_resistence for b in bridge_copies(ge, edge_id)}


# =========================================================================== wear
def wear_graph(max_res=2, n=2):
    """BASE --road(walk 1, moto 1)-- A --bridge BR(walk 2, moto 1)-- T1.  Moto trip = 2 ticks, walk = 3."""
    ge = build_graph_e([base_vertex(), transit_vertex("A"), tower_vertex("T1")])
    link_road(ge, "BASE", "A", 1, 1)
    link_bridge(ge, "A", "T1", 2, 1, max_resistence=max_res, edge_id="BR")
    ge.get_vertex_by_id("T1").build_tower()
    soldiers = [make_soldier(f"S{i + 1}") for i in range(n)]
    station(ge, "BASE", soldiers)
    return ge, nav_controller(ge), soldiers


def test_walking_across_a_bridge_does_not_wear_it():
    ge, c, (s1, _) = wear_graph()
    send(c, [s1], "T1", WALK)
    tick(c, 4)
    assert present_at(ge, s1) == ["T1"]
    assert res(ge) == {2}


def test_moto_wear_is_applied_when_the_crossing_ends_not_before():
    ge, c, (s1, _) = wear_graph()
    send(c, [s1], "T1", MOTO)
    assert res(ge) == {2}
    tick(c, 1)                      # road finished, now inside the bridge
    assert res(ge) == {2}
    tick(c, 1)                      # bridge finished
    assert res(ge) == {1}
    assert present_at(ge, s1) == ["T1"]


def test_bridge_available_while_resistance_remains():
    ge, c, (s1, _) = wear_graph(max_res=2)
    send(c, [s1], "T1", MOTO)
    assert tick(c, 2) == []
    assert all(b.aviable for b in bridge_copies(ge, "BR") if b.origin == "A")


def move_back_to_base(ge, soldier):
    """Test shortcut: put an arrived soldier back at BASE for another trip in the same direction."""
    ge.get_vertex_by_id("T1").soldiers.remove(soldier)
    ge.get_vertex_by_id("BASE").soldiers.append(soldier)


def test_bridge_collapses_when_resistance_reaches_zero():
    ge, c, (s1, _) = wear_graph(max_res=2)
    send(c, [s1], "T1", MOTO)
    assert tick(c, 2) == []
    move_back_to_base(ge, s1)
    send(c, [s1], "T1", MOTO)
    collapsed = tick(c, 2)
    assert res(ge) == {0}
    assert all(not b.aviable for b in bridge_copies(ge, "BR") if b.origin == "A")
    assert len(collapsed) == 1 and collapsed[0].id == "BR"


def test_collapse_is_reported_only_once():
    ge, c, (s1, _) = wear_graph(max_res=1)
    send(c, [s1], "T1", MOTO)
    assert len(tick(c, 2)) == 1
    assert tick(c, 3) == []


def test_collapsed_bridge_is_excluded_from_new_requests():
    ge, c, (s1, s2) = wear_graph(max_res=1)
    send(c, [s1], "T1", MOTO)
    tick(c, 2)
    assert c.dijkstra_path_move("BASE", "T1", MOTO) is None
    assert c.dijkstra_path_move("BASE", "T1", WALK) is None
    with pytest.raises(ValueError):
        send(c, [s2], "T1", WALK)


@pytest.mark.xfail(reason="Pending in the dynamic-bridges module: the controller calls _degrade_bridge once per "
                          "soldier, so two soldiers on one motorcycle wear the bridge twice. Remove this marker "
                          "when that module identifies the shared vehicle.")
def test_two_soldiers_on_one_moto_wear_the_bridge_only_once():
    """PDF: each motorcycle that finishes crossing reduces resistance by one, whatever the occupants."""
    ge, c, (s1, s2) = wear_graph(max_res=3)
    send(c, [s1, s2], "T1", MOTO)
    tick(c, 2)
    assert present_at(ge, s1) == ["T1"] and present_at(ge, s2) == ["T1"]
    assert res(ge) == {2}


def test_two_separate_motos_wear_the_bridge_twice():
    ge, c, (s1, s2) = wear_graph(max_res=3)
    send(c, [s1], "T1", MOTO)
    send(c, [s2], "T1", MOTO)
    tick(c, 2)
    assert res(ge) == {1}


def test_bridge_wear_is_visible_from_both_ends():
    """The undirected bridge is stored once per endpoint; wear must not depend on the crossing direction."""
    ge, c, (s1, _) = wear_graph(max_res=3)
    send(c, [s1], "T1", MOTO)
    tick(c, 2)
    assert res_all_copies(ge) == {2}, "both stored copies of the bridge must show the same resistance"


# =========================================================================== crossing already in progress
@pytest.mark.parametrize("mode", [WALK, MOTO])
def test_crossing_in_progress_finishes_even_if_the_bridge_collapses(mode):
    ge, c, (s1, _) = wear_graph(max_res=1)
    send(c, [s1], "T1", mode)
    tick(c, 1)                                  # now inside the bridge
    inside = s1.current_edge
    left = s1.remaining_edge_time
    collapse_bridge(ge, "BR")
    notify_connectivity(c)
    assert s1.current_edge is inside and s1.remaining_edge_time == left
    tick(c, 3)
    assert s1.in_transit is False and present_at(ge, s1) == ["T1"]
    assert all(b.currenly_resistence >= 0 for b in bridge_copies(ge, "BR"))


def test_soldier_finishing_a_crossing_after_collapse_gets_its_tower_slot():
    ge, c, (s1, _) = wear_graph(max_res=1)
    send(c, [s1], "T1", WALK)
    tick(c, 1)
    collapse_bridge(ge, "BR")
    notify_connectivity(c)
    tick(c, 3)
    t1 = ge.get_vertex_by_id("T1")
    assert [s.id for s in t1.soldiers] == ["S1"] and t1.reserved_soldiers == []


# =========================================================================== re-routing
def detour_graph():
    """BASE-A (walk 2) ; A-B bridge BX (walk 1) ; A-C (2) ; C-B (2) ; B-T1 (1).
    Normal walk: BASE,A,B,T1 = 4.  Detour without BX: BASE,A,C,B,T1 = 7."""
    ge = build_graph_e([base_vertex(), transit_vertex("A"), transit_vertex("B"), transit_vertex("C"),
                        tower_vertex("T1")])
    link_road(ge, "BASE", "A", 2, 1)
    link_bridge(ge, "A", "B", 1, 1, max_resistence=5, edge_id="BX")
    link_road(ge, "A", "C", 2, 1)
    link_road(ge, "C", "B", 2, 1)
    link_road(ge, "B", "T1", 1, 1)
    ge.get_vertex_by_id("T1").build_tower()
    s = make_soldier("S1")
    station(ge, "BASE", [s])
    return ge, nav_controller(ge), s


def waiting_graph():
    """Same as detour_graph but WITHOUT the A-C-B alternative: if BX falls there is no route."""
    ge = build_graph_e([base_vertex(), transit_vertex("A"), transit_vertex("B"), tower_vertex("T1")])
    link_road(ge, "BASE", "A", 2, 1)
    link_bridge(ge, "A", "B", 1, 1, max_resistence=5, edge_id="BX")
    link_road(ge, "B", "T1", 1, 1)
    ge.get_vertex_by_id("T1").build_tower()
    s = make_soldier("S1")
    station(ge, "BASE", [s])
    return ge, nav_controller(ge), s


def stop_at_a(ge, c, s):
    """Walk BASE->T1, collapse BX before the soldier reaches A (hook NOT called): he stops at A."""
    send(c, [s], "T1", WALK)
    collapse_bridge(ge, "BX")
    tick(c, 2)


# ---------------------------------------------------------------- hook while a leg is in progress
def test_hook_reroutes_the_remaining_legs_without_interrupting_the_current_one():
    ge, c, s = detour_graph()
    send(c, [s], "T1", WALK)
    tick(c, 1)
    first_edge, left = s.current_edge, s.remaining_edge_time
    collapse_bridge(ge, "BX")
    notify_connectivity(c)
    assert s.route == ["BASE", "A", "C", "B", "T1"]
    assert s.current_edge is first_edge and s.remaining_edge_time == left


def test_hook_detour_is_followed_until_arrival():
    ge, c, s = detour_graph()
    send(c, [s], "T1", WALK)
    tick(c, 1)
    collapse_bridge(ge, "BX")
    notify_connectivity(c)
    tick(c, 5)
    assert s.in_transit is True                    # 1 + 2 + 2 + 1 = 6 ticks after the hook
    tick(c, 1)
    assert s.in_transit is False and present_at(ge, s) == ["T1"]
    assert reserved_ids(ge, "T1") == []


def test_hook_does_not_change_a_trip_that_is_not_affected():
    ge, c, s = detour_graph()
    send(c, [s], "T1", WALK)
    tick(c, 1)
    route_before = list(s.route)
    notify_connectivity(c)
    assert s.route == route_before


def test_hook_on_last_leg_does_not_touch_the_trip():
    ge, c, s = detour_graph()
    send(c, [s], "B", WALK)               # BASE, A, B
    tick(c, 2)                            # now on A->B (the bridge itself)
    left = s.remaining_edge_time
    collapse_bridge(ge, "BX")
    notify_connectivity(c)
    assert s.remaining_edge_time == left and s.route == ["A", "B"]


def test_hook_without_alternative_lets_soldier_finish_current_leg_and_wait_next_vertex():
    ge, c, s = waiting_graph()
    send(c, [s], "T1", WALK)
    tick(c, 1)
    collapse_bridge(ge, "BX")
    notify_connectivity(c)
    assert s.in_transit and s.current_edge is not None           # still walking BASE->A
    tick(c, 1)
    assert s.current_edge is None and s.remaining_edge_time == 0.0
    assert s.route[0] == "A" and s.route[-1] == "T1"
    assert "S1" in moving_ids(c)


# ---------------------------------------------------------------- update() alone (no hook)
def test_update_reroutes_by_itself_when_the_next_bridge_is_down_at_the_junction():
    ge, c, s = detour_graph()
    send(c, [s], "T1", WALK)
    collapse_bridge(ge, "BX")
    tick(c, 2)
    assert s.route == ["A", "C", "B", "T1"]
    assert s.current_edge.destiny == "C" and s.remaining_edge_time == 2.0


def test_soldier_waits_at_the_junction_when_there_is_no_detour():
    ge, c, s = waiting_graph()
    stop_at_a(ge, c, s)
    assert s.in_transit is True and s.current_edge is None and s.remaining_edge_time == 0.0
    assert s.route[0] == "A" and s.route[-1] == "T1"
    assert moving_ids(c) == ["S1"]
    assert present_at(ge, s) == [] or present_at(ge, s) == ["A"]
    assert reserved_ids(ge, "T1") == ["S1"], "the tower slot stays reserved while he waits"


def test_waiting_soldier_does_not_move_on_later_ticks():
    ge, c, s = waiting_graph()
    stop_at_a(ge, c, s)
    state = (list(s.route), s.current_edge, s.remaining_edge_time)
    tick(c, 5)
    assert (list(s.route), s.current_edge, s.remaining_edge_time) == state
    assert s.in_transit is True


# ---------------------------------------------------------------- resuming
def test_hook_keeps_soldier_waiting_while_there_is_still_no_route():
    ge, c, s = waiting_graph()
    stop_at_a(ge, c, s)
    notify_connectivity(c)
    assert s.current_edge is None and s.route[0] == "A" and s.route[-1] == "T1"


def test_hook_resumes_the_trip_from_the_waiting_vertex_when_the_bridge_is_rebuilt():
    ge, c, s = waiting_graph()
    stop_at_a(ge, c, s)
    rebuild_bridge(ge, "BX")
    notify_connectivity(c)
    assert s.route == ["A", "B", "T1"]
    assert s.current_edge.origin == "A" and s.current_edge.destiny == "B"
    assert s.remaining_edge_time == 1.0


def test_resumed_trip_reaches_the_tower():
    ge, c, s = waiting_graph()
    stop_at_a(ge, c, s)
    rebuild_bridge(ge, "BX")
    notify_connectivity(c)
    tick(c, 2)
    assert s.in_transit is False
    t1 = ge.get_vertex_by_id("T1")
    assert [x.id for x in t1.soldiers] == ["S1"] and t1.reserved_soldiers == []
    assert moving_ids(c) == []


def multi_leg_graph():
    """BASE-A road ; A-B bridge BR1 ; B-C road ; C-T1 bridge BR2."""
    ge = build_graph_e([base_vertex(), transit_vertex("A"), transit_vertex("B"), transit_vertex("C"),
                        tower_vertex("T1")])
    link_road(ge, "BASE", "A", 1, 1)
    link_bridge(ge, "A", "B", 1, 1, edge_id="BR1")
    link_road(ge, "B", "C", 1, 1)
    link_bridge(ge, "C", "T1", 1, 1, edge_id="BR2")
    ge.get_vertex_by_id("T1").build_tower()
    s = make_soldier("S1")
    station(ge, "BASE", [s])
    return ge, nav_controller(ge), s


def test_hook_does_not_corrupt_route_of_waiting_soldier_when_still_unreachable():
    ge, c, s = multi_leg_graph()
    send(c, [s], "T1", WALK)
    collapse_bridge(ge, "BR1")
    tick(c, 1)                                   # reaches A, cannot go on -> waits with the old route
    assert s.current_edge is None
    collapse_bridge(ge, "BR2")
    before = list(s.route)
    notify_connectivity(c)
    assert s.current_edge is None
    assert s.route == before


def test_hook_resumes_only_when_the_whole_way_is_open():
    ge, c, s = multi_leg_graph()
    send(c, [s], "T1", WALK)
    collapse_bridge(ge, "BR1")
    tick(c, 1)
    collapse_bridge(ge, "BR2")
    rebuild_bridge(ge, "BR1")                    # only the first one is back
    notify_connectivity(c)
    assert s.current_edge is None                # still no way to T1
    rebuild_bridge(ge, "BR2")
    notify_connectivity(c)
    assert s.route == ["A", "B", "C", "T1"] and s.current_edge is not None


def test_hook_with_no_moving_soldiers_is_harmless():
    ge, c, _ = detour_graph()
    notify_connectivity(c)
    assert moving_ids(c) == []
