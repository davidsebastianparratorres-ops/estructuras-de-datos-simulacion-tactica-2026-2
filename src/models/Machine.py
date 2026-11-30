from dataclasses import dataclass

from src.models.TypeMachine import MACHINE_CATALOG, TypeMachine


@dataclass
class Machine:
    machine_type: TypeMachine
    id: str
    max_resistance: int
    reward: int

    @classmethod
    def from_catalog(cls, machine_id: str, machine_type: TypeMachine) -> "Machine":
        specs = MACHINE_CATALOG[machine_type]
        return cls(
            machine_type=machine_type,
            id=machine_id,
            max_resistance=int(specs["max_resistance"]),
            reward=int(specs["reward"]),
        )