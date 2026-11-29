"""Ground navigation 1/4 - GraphEController.dijkstra_path_move (+ MST must tolerate disabled edges)"""
import pytest

from tests.helpers import (MOTO, WALK, base_vertex, build_graph_e, collapse_bridge, link_bridge, link_road,
                           mst_as_pairs, nav_controller, tower_vertex, transit_vertex)


def routes_graph():
    """Walk: BASE-B-T1 = 2 (edges without moto_time).  Moto: BASE-A-T1 = 2 (walk would cost 4)."""
    ge = build_graph_e([base_vertex(), transit_vertex("A"), transit_vertex("B"), tower_vertex("T1")])
    link_road(ge, "BASE", "A", 2, 1)
    link_road(ge, "A", "T1", 2, 1)
    link_road(ge, "BASE", "B", 1, None)
    link_road(ge, "B", "T1", 1, None)
    return ge, nav_controller(ge)


# --------------------------------------------------------------------------- modes
def test_walk_takes_the_walk_fastest_route_even_through_walk_only_edges():
    _, c = routes_graph()
    assert c.dijkstra_path_move("BASE", "T1", WALK) == ["BASE", "B", "T1"]


def test_moto_avoids_edges_that_forbid_moto():
    _, c = routes_graph()
    assert c.dijkstra_path_move("BASE", "T1", MOTO) == ["BASE", "A", "T1"]


def test_walk_avoids_edges_that_forbid_walking():
    ge = build_graph_e([base_vertex(), transit_vertex("A"), tower_vertex("T1")])
    link_road(ge, "BASE", "A", None, 1)   # moto only
    link_road(ge, "A", "T1", 5, 1)
    c = nav_controller(ge)
    assert c.dijkstra_path_move("BASE", "T1", WALK) is None
    assert c.dijkstra_path_move("BASE", "T1", MOTO) == ["BASE", "A", "T1"]


def test_edge_without_any_mode_is_disabled_for_both():
    ge = build_graph_e([base_vertex(), tower_vertex("T1")])
    link_road(ge, "BASE", "T1", None, None)
    c = nav_controller(ge)
    assert c.dijkstra_path_move("BASE", "T1", WALK) is None
    assert c.dijkstra_path_move("BASE", "T1", MOTO) is None


def test_same_graph_gives_different_routes_per_mode():
    _, c = routes_graph()
    assert c.dijkstra_path_move("BASE", "T1", WALK) != c.dijkstra_path_move("BASE", "T1", MOTO)


# --------------------------------------------------------------------------- shape of the result
def test_route_starts_at_origin_ends_at_target_and_holds_ids():
    _, c = routes_graph()
    path = c.dijkstra_path_move("BASE", "T1", WALK)
    assert isinstance(path, list) and path[0] == "BASE" and path[-1] == "T1"
    assert all(isinstance(v, str) for v in path)


def test_origin_equal_to_target_returns_single_vertex_route():
    _, c = routes_graph()
    assert c.dijkstra_path_move("A", "A", WALK) == ["A"]


def test_route_works_in_both_directions():
    _, c = routes_graph()
    assert c.dijkstra_path_move("T1", "BASE", WALK) == ["T1", "B", "BASE"]


def test_prefers_lowest_total_time_not_fewest_edges():
    ge = build_graph_e([base_vertex(), transit_vertex("X"), transit_vertex("Y"), tower_vertex("T1")])
    link_road(ge, "BASE", "T1", 10, 10)
    link_road(ge, "BASE", "X", 1, 1)
    link_road(ge, "X", "Y", 1, 1)
    link_road(ge, "Y", "T1", 1, 1)
    assert nav_controller(ge).dijkstra_path_move("BASE", "T1", WALK) == ["BASE", "X", "Y", "T1"]


def test_relaxes_every_edge_of_every_vertex():
    """The best route is NOT through the first edge listed at BASE."""
    ge = build_graph_e([base_vertex(), transit_vertex("A"), transit_vertex("B"), tower_vertex("T1")])
    link_road(ge, "BASE", "A", 9, 9)      # listed first, bad
    link_road(ge, "A", "T1", 9, 9)
    link_road(ge, "BASE", "B", 1, 1)
    link_road(ge, "B", "T1", 1, 1)
    assert nav_controller(ge).dijkstra_path_move("BASE", "T1", WALK) == ["BASE", "B", "T1"]


def test_unreachable_vertex_returns_none():
    ge = build_graph_e([base_vertex(), transit_vertex("A"), transit_vertex("ISLAND")])
    link_road(ge, "BASE", "A", 1, 1)
    assert nav_controller(ge).dijkstra_path_move("BASE", "ISLAND", WALK) is None


def test_searching_does_not_modify_the_graph():
    ge, c = routes_graph()
    before = [(v.id, len(v.edges), len(v.soldiers)) for v in ge.vertex]
    c.dijkstra_path_move("BASE", "T1", WALK)
    c.dijkstra_path_move("BASE", "T1", MOTO)
    assert [(v.id, len(v.edges), len(v.soldiers)) for v in ge.vertex] == before


# --------------------------------------------------------------------------- bridges
def bridge_graph(aviable=True, resistence=2):
    """BASE-T1 through a 1-tick bridge BR, or the longer BASE-A-T1 (4 ticks)."""
    ge = build_graph_e([base_vertex(), transit_vertex("A"), tower_vertex("T1")])
    link_bridge(ge, "BASE", "T1", 1, 1, max_resistence=2, currenly_resistence=resistence,
                aviable=aviable, edge_id="BR")
    link_road(ge, "BASE", "A", 2, 2)
    link_road(ge, "A", "T1", 2, 2)
    return ge, nav_controller(ge)


@pytest.mark.parametrize("mode", [WALK, MOTO])
def test_available_bridge_is_used(mode):
    _, c = bridge_graph()
    assert c.dijkstra_path_move("BASE", "T1", mode) == ["BASE", "T1"]


@pytest.mark.parametrize("aviable,resistence", [(False, 2), (True, 0), (False, 0)])
@pytest.mark.parametrize("mode", [WALK, MOTO])
def test_unusable_bridge_is_avoided(aviable, resistence, mode):
    _, c = bridge_graph(aviable=aviable, resistence=resistence)
    assert c.dijkstra_path_move("BASE", "T1", mode) == ["BASE", "A", "T1"]


@pytest.mark.parametrize("origin,target", [("BASE", "T1"), ("T1", "BASE")])
def test_collapsed_bridge_is_avoided_from_both_ends(origin, target):
    ge, c = bridge_graph()
    collapse_bridge(ge, "BR")
    path = c.dijkstra_path_move(origin, target, WALK)
    assert path is not None and "A" in path and len(path) == 3


def test_returns_none_when_the_only_connection_is_a_collapsed_bridge():
    ge = build_graph_e([base_vertex(), tower_vertex("T1")])
    link_bridge(ge, "BASE", "T1", 1, 1, edge_id="BR")
    collapse_bridge(ge, "BR")
    c = nav_controller(ge)
    assert c.dijkstra_path_move("BASE", "T1", WALK) is None
    assert c.dijkstra_path_move("BASE", "T1", MOTO) is None


def test_route_is_recomputed_after_a_bridge_is_restored():
    ge = build_graph_e([base_vertex(), tower_vertex("T1")])
    link_bridge(ge, "BASE", "T1", 1, 1, edge_id="BR")
    c = nav_controller(ge)
    collapse_bridge(ge, "BR")
    assert c.dijkstra_path_move("BASE", "T1", WALK) is None
    from tests.helpers import rebuild_bridge
    rebuild_bridge(ge, "BR")
    assert c.dijkstra_path_move("BASE", "T1", WALK) == ["BASE", "T1"]


# --------------------------------------------------------------------------- MST vs disabled edges
def test_mst_ignores_edges_that_have_no_walk_time():
    """T_E uses walk time; an edge with walk_time=None (moto only) cannot be part of it."""
    ge = build_graph_e([base_vertex(), transit_vertex("A"), transit_vertex("B")])
    link_road(ge, "BASE", "A", None, 1)
    link_road(ge, "BASE", "B", 3, 3)
    link_road(ge, "B", "A", 2, 2)
    mst = nav_controller(ge).build_mst_prim()
    assert mst_as_pairs(mst) == {frozenset(("BASE", "B")): 3, frozenset(("B", "A")): 2}
