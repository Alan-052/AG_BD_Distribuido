import random
from typing import List, Optional, Tuple
import mysql.connector

from src.config.db_config import DBConfig, DB_CONFIG
from src.domain.models.statistics import GenerationStatistics


class MySQLRepository:
    TABLE = "estadisticas"

    def __init__(self, config: DBConfig = DB_CONFIG):
        self.config = config
        self.source_conn = None
        self.replica_conn = None

    def connect(self) -> None:
        # 1. Escrituras obligatorias al Master (.25)
        self.source_conn = mysql.connector.connect(
            host=self.config.master_host,
            port=self.config.port,
            user=self.config.user,
            password=self.config.password,
            database=self.config.database
        )

        # 2. Elegir una Réplica al azar de la granja (.26, .27 o .28) para las lecturas
        chosen_replica = random.choice(self.config.replica_hosts)
        try:
            self.replica_conn = mysql.connector.connect(
                host=chosen_replica,
                port=self.config.port,
                user=self.config.user,
                password=self.config.password,
                database=self.config.database
            )
        except Exception:
            # Fallback al Master si ninguna réplica responde
            self.replica_conn = self.source_conn

    def save_statistics(self, stats: GenerationStatistics) -> None:
        """Los INSERT van directito al Master (.25)."""
        cur = self.source_conn.cursor()
        cur.execute(
            f"INSERT INTO {self.TABLE} (mejor_aptitud, peor_aptitud, promedio, desv_estandar) "
            "VALUES (%s, %s, %s, %s)",
            (stats.mejor_aptitud, stats.peor_aptitud, stats.promedio, stats.desv_estandar))
        self.source_conn.commit()
        cur.close()

    def get_best_historical(self) -> Optional[Tuple]:
        """Los SELECT consultan la réplica que nos tocó al azar."""
        cur = self.replica_conn.cursor()
        cur.execute(
            f"SELECT generacion, mejor_aptitud, peor_aptitud, promedio, desv_estandar "
            f"FROM {self.TABLE} ORDER BY mejor_aptitud ASC LIMIT 1")
        row = cur.fetchone()
        cur.close()
        return row

    def close(self) -> None:
        if self.source_conn and self.source_conn.is_connected():
            self.source_conn.close()
        if self.replica_conn and self.replica_conn.is_connected() and self.replica_conn != self.source_conn:
            self.replica_conn.close()