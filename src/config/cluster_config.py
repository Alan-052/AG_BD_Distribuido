"""Configuración de los nodos físicos disponibles en el clúster."""
from dataclasses import dataclass
from typing import List


@dataclass
class NodeSpec:
    name: str
    ip: str
    is_master: bool = False
    default_cores: int = 1


CLUSTER_NODES: List[NodeSpec] = [
    NodeSpec(name="Nodo 1 (Maestro)", ip="192.168.3.25", is_master=True, default_cores=2),
    NodeSpec(name="Nodo 2",           ip="192.168.3.26", is_master=False, default_cores=2),
    NodeSpec(name="Nodo 3",           ip="192.168.3.27", is_master=False, default_cores=2),
    NodeSpec(name="Nodo 4",           ip="192.168.3.28", is_master=False, default_cores=2),
]