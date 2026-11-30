from abc import ABC
from dataclasses import dataclass

@dataclass

class Edge(ABC):
    origin:str
    id:str
    destiny:str