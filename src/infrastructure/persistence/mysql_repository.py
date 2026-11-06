"""Conexión a MySQL e inserciones en la tabla 'estadisticas'."""
from typing import List, Optional, Tuple

import mysql.connector

from src.config.db_config import DBConfig, DB_CONFIG
from src.domain.models.statistics import GenerationStatistics


class MySQLRepository:
    TABLE = "estadisticas"

    def __init__(self, config: DBConfig = DB_CONFIG):
        self.config = config
        self._conn = None

    def connect(self) -> None:
        # Se conecta primero sin base de datos para poder crearla si no existe
        conn = mysql.connector.connect(
            host=self.config.host, port=self.config.port,
            user=self.config.user, password=self.config.password)
        cur = conn.cursor()
        cur.execute(f"CREATE DATABASE IF NOT EXISTS {self.config.database}")
        conn.database = self.config.database
        cur.execute(f"""
            CREATE TABLE IF NOT EXISTS {self.TABLE} (
                generacion    INT AUTO_INCREMENT PRIMARY KEY,
                mejor_aptitud DOUBLE,
                peor_aptitud  DOUBLE,
                promedio      DOUBLE,
                desv_estandar DOUBLE
            )""")
        conn.commit()
        cur.close()
        self._conn = conn

    def save_statistics(self, stats: GenerationStatistics) -> None:
        cur = self._conn.cursor()
        cur.execute(
            f"INSERT INTO {self.TABLE} (mejor_aptitud, peor_aptitud, promedio, desv_estandar) "
            "VALUES (%s, %s, %s, %s)",
            (stats.mejor_aptitud, stats.peor_aptitud, stats.promedio, stats.desv_estandar))
        self._conn.commit()
        cur.close()

    def save_many(self, stats_list: List[GenerationStatistics]) -> None:
        for s in stats_list:
            self.save_statistics(s)

    def get_best_historical(self) -> Optional[Tuple]:
        """Registro con la mejor aptitud (menor distancia) de todo el historial."""
        cur = self._conn.cursor()
        cur.execute(
            f"SELECT generacion, mejor_aptitud, peor_aptitud, promedio, desv_estandar "
            f"FROM {self.TABLE} ORDER BY mejor_aptitud ASC LIMIT 1")
        row = cur.fetchone()
        cur.close()
        return row

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None
