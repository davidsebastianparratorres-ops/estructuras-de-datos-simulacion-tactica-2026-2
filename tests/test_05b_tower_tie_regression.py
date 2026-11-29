"""Regression for select_towers: a LOWER score must never beat a higher one because of equal D_T / smaller id."""
from tests.helpers import base_vertex, build_graph_e, controllers, line_graph_m_three_corridors, tower_vertex


def test_lower_score_with_same_distance_and_smaller_id_does_not_win():
    # T2 covers e3 (C=30), T1 covers e1 (C=10); both at D_T=1, D0=1 -> S(T2)=15, S(T1)=5.
    # T2 is listed first: the id comparison "T1" < "T2" must not replace the better-scored tower.
    towers = [tower_vertex("T2", x=45, radius=1), tower_vertex("T1", x=5, radius=1)]
    ge = build_graph_e([base_vertex()] + towers)
    ctrl, _ = controllers(ge, line_graph_m_three_corridors())
    mst = [("BASE", "T1", 1.0), ("BASE", "T2", 1.0)]
    assert [t.id for t in ctrl.select_towers(1, 1.0, mst)] == ["T2"]
    assert [t.id for t in ctrl.select_towers(2, 1.0, mst)] == ["T2", "T1"]
