
from dataclasses import dataclass, field
from math import isfinite
from src.models.GraphE import GraphE
from src.models.GraphM import GraphM
from src.models.Parameters import Parameters
from src.models.Helicopter import Helicopter


@dataclass
class Scenery:
    graph_e: GraphE
    graph_m: GraphM
    parameters: Parameters
    helicopters: list[Helicopter] = field(default_factory=list)
    available_budget: float = field(init=False)

    def __post_init__(self) -> None:
        """Initialize the shared simulation budget."""

        if (
            not isfinite(self.parameters.initial_budget)
            or self.parameters.initial_budget < 0
        ):
            raise ValueError(
                "El presupuesto inicial debe ser finito y no negativo."
            )

        self.available_budget = self.parameters.initial_budget
