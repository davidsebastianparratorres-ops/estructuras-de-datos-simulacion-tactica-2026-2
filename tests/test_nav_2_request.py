"""Ground navigation 2/4 - Tower capacity model + GraphEController.request_ground_move

NOTE: request_ground_move is called with keyword arguments (soldiers, origin, target, mode) so the
tests do not depend on the parameter order.
"""
import pytest

from tests.helpers import (MOTO, WALK, base_vertex, build_graph_e, collapse_bridge, link_bridge, link_road,
                           make_soldier, moving_ids, nav_controller, present_at, reserved_ids, snapshot,
                           station, tower_vertex, transit_vertex)


# =========================================================================== Tower model
def new_tower():
    return tower_vertex("T")


def test_empty_tower_has_capacity_up_to_three():
    t = new_tower()
    assert t.has_capacity(1) and t.has_capacity(2) and t.has_capacity(3)
    assert not t.has_capacity(4)


def test_capacity_counts_present_soldiers_and_reservations():
    t = new_tower()
    t.soldiers.append(make_soldier("S1"))
    t.reserved_soldiers.append(make_soldier("S2"))
    assert t.has_capacity(1) is True
    assert t.has_capacity(2) is False


def test_full_tower_has_no_capacity():
    t = new_tower()
    t.soldiers.extend([make_soldier("S1"), make_soldier("S2")])
    t.reserved_soldiers.append(make_soldier("S3"))
    assert t.has_capacity(1) is False


def test_reserve_soldiers_stores_them_without_occupying():
    t = new_tower()
    s = make_soldier("S1")
    t.reserve_soldiers([s])
    assert [x.id for x in t.reserved_soldiers] == ["S1"] and t.soldiers == []


def test_reserve_over_capacity_raises_and_changes_nothing():
    t = new_tower()
    t.soldiers.extend([make_soldier("S1"), make_soldier("S2")])
    with pytest.raises(ValueError):
        t.reserve_soldiers([make_soldier("S3"), make_soldier("S4")])
    assert t.reserved_soldiers == []


def test_confirm_arrival_moves_soldier_from_reserved_to_present():
    t = new_tower()
    s = make_soldier("S1")
    t.reserve_soldiers([s])
    t.confirm_arrival([s])
    assert [x.id for x in t.soldiers] == ["S1"] and t.reserved_soldiers == []


def test_confirm_arrival_without_reservation_raises():
    t = new_tower()
    with pytest.raises(ValueError):
        t.confirm_arrival([make_soldier("S1")])


def test_release_reservation_frees_the_slot():
    t = new_tower()
    s = make_soldier("S1")
    t.reserve_soldiers([s])
    t.release_reservation([s])
    assert t.reserved_soldiers == []


# =========================================================================== request_ground_move
def request_graph():
    """BASE has S1,S2,S3.  A is a crossroads.  T1/T3 built towers, T2 not built.
    ISLAND is unreachable; Q is only reachable through a collapsed bridge."""
    ge = build_graph_e([base_vertex(), transit_vertex("A"), tower_vertex("T1"), tower_vertex("T2"),
                        tower_vertex("T3"), transit_vertex("ISLAND"), transit_vertex("Q")])
    link_road(ge, "BASE", "A", 2, 1)
    link_road(ge, "A", "T1", 3, 2)
    link_road(ge, "A", "T2", 3, 2)
    link_road(ge, "A", "T3", 3, 2)
    link_bridge(ge, "A", "Q", 1, 1, edge_id="BRQ")
    collapse_bridge(ge, "BRQ")
    ge.get_vertex_by_id("T1").build_tower()
    ge.get_vertex_by_id("T3").build_tower()
    soldiers = [make_soldier("S1"), make_soldier("S2"), make_soldier("S3")]
    station(ge, "BASE", soldiers)
    return ge, nav_controller(ge), soldiers


def args(soldiers, target, mode=WALK, origin="BASE"):
    return dict(soldiers=soldiers, origin=origin, target=target, mode=mode)


def assert_rejected(ge, ctrl, soldiers, kwargs):
    before = snapshot(ge, ctrl, soldiers)
    with pytest.raises(ValueError):
        ctrl.request_ground_move(**kwargs)
    assert snapshot(ge, ctrl, soldiers) == before, "a rejected request must not modify any state"


# ---------------------------------------------------------------- accepted requests
def test_walk_request_sets_up_the_trip():
    ge, c, (s1, s2, s3) = request_graph()
    c.request_ground_move(**args([s1], "T1"))
    assert s1.in_transit is True
    assert s1.route == ["BASE", "A", "T1"]
    assert s1.transport_mode == WALK
    assert s1.current_edge.origin == "BASE" and s1.current_edge.destiny == "A"
    assert s1.remaining_edge_time == 2.0


def test_request_removes_soldier_from_origin_and_tracks_it_as_moving():
    ge, c, (s1, s2, s3) = request_graph()
    c.request_ground_move(**args([s1], "T1"))
    assert present_at(ge, s1) == []
    assert [x.id for x in ge.get_vertex_by_id("BASE").soldiers] == ["S2", "S3"]
    assert moving_ids(c) == ["S1"]


def test_request_reserves_capacity_in_target_tower_without_occupying_it():
    ge, c, (s1, s2, s3) = request_graph()
    c.request_ground_move(**args([s1], "T1"))
    t1 = ge.get_vertex_by_id("T1")
    assert reserved_ids(ge, "T1") == ["S1"] and t1.soldiers == []


def test_moto_request_with_two_soldiers_uses_moto_times():
    ge, c, (s1, s2, s3) = request_graph()
    c.request_ground_move(**args([s1, s2], "T1", MOTO))
    for s in (s1, s2):
        assert s.in_transit and s.transport_mode == MOTO and s.remaining_edge_time == 1.0
        assert s.route == ["BASE", "A", "T1"]
    assert reserved_ids(ge, "T1") == ["S1", "S2"]
    assert moving_ids(c) == ["S1", "S2"]


def test_moto_request_with_one_soldier_is_valid():
    ge, c, (s1, s2, s3) = request_graph()
    c.request_ground_move(**args([s1], "T1", MOTO))
    assert s1.in_transit and moving_ids(c) == ["S1"]


def test_non_tower_target_is_valid_and_reserves_nothing():
    ge, c, (s1, s2, s3) = request_graph()
    c.request_ground_move(**args([s1], "A"))
    assert s1.route == ["BASE", "A"] and moving_ids(c) == ["S1"]
    assert all(reserved_ids(ge, t) == [] for t in ("T1", "T2", "T3"))


def test_tower_can_be_filled_exactly_to_three():
    ge, c, (s1, s2, s3) = request_graph()
    ge.get_vertex_by_id("T3").soldiers.append(make_soldier("X1"))
    c.request_ground_move(**args([s1, s2], "T3", MOTO))
    assert reserved_ids(ge, "T3") == ["S1", "S2"]


def test_second_request_respects_reservations_of_the_first():
    ge, c, (s1, s2, s3) = request_graph()
    c.request_ground_move(**args([s1, s2], "T1", MOTO))
    extra = make_soldier("S4")
    station(ge, "BASE", [extra])
    assert_rejected(ge, c, [s3, extra], args([s3, extra], "T1", MOTO))   # would be 4 in a 3-slot tower
    c.request_ground_move(**args([s3], "T1"))                            # the 3rd slot is still free
    assert reserved_ids(ge, "T1") == ["S1", "S2", "S3"]


# ---------------------------------------------------------------- number of soldiers per mode
def test_walk_with_two_soldiers_is_rejected():
    ge, c, (s1, s2, s3) = request_graph()
    assert_rejected(ge, c, [s1, s2], args([s1, s2], "T1", WALK))


def test_walk_with_no_soldiers_is_rejected():
    ge, c, s = request_graph()
    assert_rejected(ge, c, s, args([], "T1", WALK))


def test_moto_with_no_soldiers_is_rejected():
    ge, c, s = request_graph()
    assert_rejected(ge, c, s, args([], "T1", MOTO))


def test_moto_with_three_soldiers_is_rejected():
    ge, c, s = request_graph()
    assert_rejected(ge, c, s, args(list(s), "T1", MOTO))


def test_same_soldier_listed_twice_is_rejected_without_changes():
    ge, c, (s1, s2, s3) = request_graph()
    assert_rejected(ge, c, [s1], args([s1, s1], "T1", MOTO))


# ---------------------------------------------------------------- soldier availability
def test_soldier_already_in_transit_is_rejected():
    ge, c, (s1, s2, s3) = request_graph()
    s1.in_transit = True
    assert_rejected(ge, c, [s1], args([s1], "T1"))


def test_soldier_not_at_origin_is_rejected():
    ge, c, (s1, s2, s3) = request_graph()
    ge.get_vertex_by_id("BASE").soldiers.remove(s1)
    station(ge, "A", [s1])
    assert_rejected(ge, c, [s1], args([s1], "T1"))


def test_soldier_that_just_left_cannot_be_sent_again():
    ge, c, (s1, s2, s3) = request_graph()
    c.request_ground_move(**args([s1], "T1"))
    with pytest.raises(ValueError):
        c.request_ground_move(**args([s1], "T1"))


# ---------------------------------------------------------------- vertices and route
def test_unknown_origin_is_rejected():
    ge, c, (s1, s2, s3) = request_graph()
    assert_rejected(ge, c, [s1], args([s1], "T1", origin="GHOST"))


def test_unknown_target_is_rejected():
    ge, c, (s1, s2, s3) = request_graph()
    assert_rejected(ge, c, [s1], args([s1], "GHOST"))


def test_origin_equal_to_target_is_rejected():
    ge, c, (s1, s2, s3) = request_graph()
    assert_rejected(ge, c, [s1], args([s1], "BASE"))


def test_unreachable_target_is_rejected():
    ge, c, (s1, s2, s3) = request_graph()
    assert_rejected(ge, c, [s1], args([s1], "ISLAND"))


def test_target_behind_a_collapsed_bridge_is_rejected():
    ge, c, (s1, s2, s3) = request_graph()
    assert_rejected(ge, c, [s1], args([s1], "Q"))


def test_mode_without_valid_route_is_rejected():
    ge = build_graph_e([base_vertex(), tower_vertex("T1")])
    link_road(ge, "BASE", "T1", 2, None)   # walk only
    ge.get_vertex_by_id("T1").build_tower()
    s = make_soldier("S1")
    station(ge, "BASE", [s])
    c = nav_controller(ge)
    assert_rejected(ge, c, [s], args([s], "T1", MOTO))
    c.request_ground_move(**args([s], "T1", WALK))
    assert s.in_transit


# ---------------------------------------------------------------- target tower rules
def test_tower_not_built_is_rejected():
    ge, c, (s1, s2, s3) = request_graph()
    assert_rejected(ge, c, [s1], args([s1], "T2"))


def test_full_tower_is_rejected():
    ge, c, (s1, s2, s3) = request_graph()
    ge.get_vertex_by_id("T3").soldiers.extend([make_soldier("X1"), make_soldier("X2"), make_soldier("X3")])
    assert_rejected(ge, c, [s1], args([s1], "T3"))


def test_tower_full_counting_reservations_is_rejected():
    ge, c, (s1, s2, s3) = request_graph()
    t3 = ge.get_vertex_by_id("T3")
    t3.soldiers.append(make_soldier("X1"))
    t3.reserved_soldiers.extend([make_soldier("R1"), make_soldier("R2")])
    assert_rejected(ge, c, [s1], args([s1], "T3"))


def test_two_soldiers_do_not_fit_when_only_one_slot_is_free():
    ge, c, (s1, s2, s3) = request_graph()
    ge.get_vertex_by_id("T3").soldiers.extend([make_soldier("X1"), make_soldier("X2")])
    assert_rejected(ge, c, [s1, s2], args([s1, s2], "T3", MOTO))
    c.request_ground_move(**args([s1], "T3"))
    assert reserved_ids(ge, "T3") == ["S1"]
