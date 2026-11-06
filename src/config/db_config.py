"""Parámetros de conexión a la base de datos MySQL replicada."""
from dataclasses import dataclass


@dataclass
class DBConfig:
    host: str = "192.168.1.10"   # IP del nodo maestro (cámbiala por la tuya)
    port: int = 3306
    user: str = "ag_user"
    password: str = "ag_password"
    database: str = "estadisticas"


DB_CONFIG = DBConfig()
