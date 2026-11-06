"""Cromosoma del TSP: permutación de las ciudades (0..n-1) sin repetidos."""
import random
from typing import List, Optional


class Individual:
    def __init__(self, chromosome: List[int]):
        self.chromosome: List[int] = chromosome
        self.distance: Optional[float] = None  # distancia total del recorrido

    @classmethod
    def random(cls, n_cities: int) -> "Individual":
        genes = list(range(n_cities))
        random.shuffle(genes)
        return cls(genes)

    def evaluate(self, matrix) -> float:
        """Calcula la distancia total (recorrido cerrado) y la guarda."""
        n = len(self.chromosome)
        total = 0.0
        for i in range(n):
            total += matrix[self.chromosome[i]][self.chromosome[(i + 1) % n]]
        self.distance = float(total)
        return self.distance

    @property
    def fitness(self) -> float:
        """Aptitud para la ruleta: inverso de la distancia total."""
        if self.distance is None:
            raise ValueError("El individuo no ha sido evaluado")
        return 1.0 / self.distance if self.distance > 0 else float("inf")

    def is_valid(self) -> bool:
        return len(set(self.chromosome)) == len(self.chromosome)

    def copy(self) -> "Individual":
        clon = Individual(list(self.chromosome))
        clon.distance = self.distance
        return clon

    def as_route(self) -> List[int]:
        """Ruta con ciudades numeradas desde 1 (para mostrar al usuario)."""
        return [c + 1 for c in self.chromosome]

    def __repr__(self) -> str:
        return f"Individual(distance={self.distance}, route={self.as_route()})"
