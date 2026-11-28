from enum import Enum

class TypeMachine(str, Enum):
    
    TANK = "tank"
    TRUCK = "truck"
    ROBOT_SOLDIER = "robot_soldier"


MACHINE_CATALOG: dict[TypeMachine, dict[str, int]]={
    TypeMachine.TANK: { "max_resistance": 200,"reward": 150},
    TypeMachine.TRUCK: { "max_resistance": 100,"reward": 100},
    TypeMachine.ROBOT_SOLDIER: {"max_resistance": 50,"reward": 50}
}