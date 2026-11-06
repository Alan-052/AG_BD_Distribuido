"""Estructura de datos con las métricas de una generación."""
from dataclasses import dataclass


@dataclass
class GenerationStatistics:
    generacion: int
    mejor_aptitud: float   # menor distancia de la población
    peor_aptitud: float    # mayor distancia de la población
    promedio: float
    desv_estandar: float

    def as_tuple(self):
        return (self.generacion, self.mejor_aptitud, self.peor_aptitud,
                self.promedio, self.desv_estandar)
