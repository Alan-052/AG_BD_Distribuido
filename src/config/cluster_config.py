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
    NodeSpec(name="Nodo 1 (Maestro)", ip="MASTER_HOST",   is_master=True,  default_cores=2),
    NodeSpec(name="Nodo 2",           ip="WORKER_HOST_1", is_master=False, default_cores=2),
    NodeSpec(name="Nodo 3",           ip="WORKER_HOST_2", is_master=False, default_cores=2),
    NodeSpec(name="Nodo 4",           ip="WORKER_HOST_3", is_master=False, default_cores=2),
]
