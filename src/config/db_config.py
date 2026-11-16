"""Parámetros de conexión al clúster con 1 Master y 3 Réplicas."""
from dataclasses import dataclass
from typing import List


@dataclass
class DBConfig:
    master_host: str = "192.168.3.25"  # Para escrituras (INSERT)
    #master_host: str = "127.0.0.1"  # Individual
    replica_hosts: List[str] = None     # Para lecturas (SELECT)
    port: int = 3306
    user: str = "usuario_replicacion"
    password: str = "contraseña"
    database: str = "base_de_datos_replicacion"

    def __post_init__(self):
        if self.replica_hosts is None:
            self.replica_hosts = [
                "192.168.3.26",
                "192.168.3.27",
                "192.168.3.28"
            ]


DB_CONFIG = DBConfig()