"""Parámetros de conexión al clúster con 1 Master y 3 Réplicas."""
from dataclasses import dataclass
from typing import List


@dataclass
class DBConfig:
    master_host: str = "CLUSTER_MASTER_IP"  # Para escrituras (INSERT)
    #master_host: str = "CLUSTER_NODES"  # Individual
    replica_hosts: List[str] = None     # Para lecturas (SELECT)
    port: int = 3306
    user: str = "REP_USER" #usuario de la rep
    password: str = "una contraseña" #una contraseña secreta
    database: str = "base_de_datos_replicacion_nombre" #nombre de la BD

    def __post_init__(self):
        if self.replica_hosts is None:
            self.replica_hosts = [
                "CLUSTER_NODES",
            ]


DB_CONFIG = DBConfig()