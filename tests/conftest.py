import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


@pytest.fixture(autouse=True)
def _simulate_degrade_bridge(monkeypatch):
    """The dynamic-bridges module (another team member) owns GraphEController._degrade_bridge.

    While it does not exist, this stand-in is installed so the ground-navigation tests can run.
    Once the real method exists, the real one is used and this fixture does nothing.

    Simulated contract: called when a motorcycle finishes crossing `bridge`.
      * if the bridge is already collapsed (a crossing that started earlier) -> no wear, returns False
      * otherwise currenly_resistence -= 1 on EVERY copy with that id (undirected bridge stored twice)
      * when it reaches 0 -> aviable = False on every copy and returns True (collapsed now)
    """
    from src.controllers.GraphEController import GraphEController
    from src.models.Bridge import Bridge

    if hasattr(GraphEController, "_degrade_bridge"):
        return

    def _degrade_bridge(self, bridge):
        if bridge.currenly_resistence <= 0:
            return False
        copies = [e for v in self.graph_e.vertex for e in v.edges
                  if isinstance(e, Bridge) and e.id == bridge.id]
        for c in copies:
            c.currenly_resistence -= 1
        if bridge.currenly_resistence <= 0:
            for c in copies:
                c.aviable = False
            return True
        return False

    monkeypatch.setattr(GraphEController, "_degrade_bridge", _degrade_bridge, raising=False)