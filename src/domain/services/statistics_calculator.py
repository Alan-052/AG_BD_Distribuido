"""Cálculo de métricas estadísticas de una población."""
from typing import List

import numpy as np

from src.domain.models.individual import Individual
from src.domain.models.statistics import GenerationStatistics


class StatisticsCalculator:
    @staticmethod
    def calculate(generation: int, population: List[Individual]) -> GenerationStatistics:
        d = np.array([ind.distance for ind in population], dtype=float)
        return GenerationStatistics(
            generacion=generation,
            mejor_aptitud=float(d.min()),
            peor_aptitud=float(d.max()),
            promedio=float(d.mean()),
            desv_estandar=float(d.std()),
        )
