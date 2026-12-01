from dataclasses import dataclass, field

from src.models.TypeMachine import MACHINE_CATALOG, TypeMachine


@dataclass
class Machine:
    type: TypeMachine
    id: str
    max_resistance: int
    reward: int
    current_resistance: int = field(init=False)
    reward_claimed: bool = False

    def __post_init__(self) -> None:
        self.current_resistance = self.max_resistance

    @property
    def is_alive(self) -> bool:
        return self.current_resistance > 0

    def receive_damage(self, amount: int | float) -> bool:
        """Apply damage and return True when the machine dies in this hit."""
        if amount < 0:
            raise ValueError("Damage amount must be non-negative.")
        if not self.is_alive:
            return False

        self.current_resistance = max(0, int(self.current_resistance - amount))
        return self.current_resistance == 0

    @classmethod
    def from_catalog(cls, machine_id: str, machine_type: TypeMachine) -> "Machine":
        specs = MACHINE_CATALOG[machine_type]
        return cls(
            type=machine_type,
            id=machine_id,
            max_resistance=int(specs["max_resistance"]),
            reward=int(specs["reward"]),
        )