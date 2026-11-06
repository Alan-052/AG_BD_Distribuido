"""Lógica del algoritmo genético para TSP: ruleta, cruce OX y mutación swap."""
import random
from typing import List, Tuple

from src.domain.models.individual import Individual


class GeneticAlgorithm:
    def __init__(self, distance_matrix, population_size: int,
                 crossover_prob: float, mutation_prob: float,
                 elitism: int = 1, seed: int = None):
        if not (0 < crossover_prob < 1) or not (0 < mutation_prob < 1):
            raise ValueError("Las probabilidades deben estar en el intervalo (0, 1)")
        if population_size < 2:
            raise ValueError("La población debe tener al menos 2 individuos")
        self.matrix = distance_matrix
        self.n_cities = len(distance_matrix)
        self.population_size = population_size
        self.crossover_prob = crossover_prob
        self.mutation_prob = mutation_prob
        self.elitism = elitism
        if seed is not None:
            random.seed(seed)

    # ---------- población ----------
    def initial_population(self) -> List[Individual]:
        pop = [Individual.random(self.n_cities) for _ in range(self.population_size)]
        self.evaluate_population(pop)
        return pop

    def evaluate_population(self, population: List[Individual]) -> None:
        for ind in population:
            ind.evaluate(self.matrix)

    # ---------- selección ----------
    def roulette_selection(self, population: List[Individual]) -> Individual:
        """Ruleta con aptitud = 1 / distancia total (menor distancia => mayor aptitud)."""
        fitnesses = [ind.fitness for ind in population]
        r = random.uniform(0, sum(fitnesses))
        acum = 0.0
        for ind, f in zip(population, fitnesses):
            acum += f
            if acum >= r:
                return ind
        return population[-1]

    # ---------- cruce (Order Crossover, sin ciudades repetidas) ----------
    def order_crossover(self, p1: Individual, p2: Individual) -> Tuple[Individual, Individual]:
        a, b = sorted(random.sample(range(self.n_cities), 2))
        return (Individual(self._ox_child(p1.chromosome, p2.chromosome, a, b)),
                Individual(self._ox_child(p2.chromosome, p1.chromosome, a, b)))

    def _ox_child(self, parent_a: List[int], parent_b: List[int], a: int, b: int) -> List[int]:
        n = len(parent_a)
        child = [None] * n
        child[a:b + 1] = parent_a[a:b + 1]
        usados = set(child[a:b + 1])
        restantes = [g for g in parent_b[b + 1:] + parent_b[:b + 1] if g not in usados]
        pos = (b + 1) % n
        for gen in restantes:
            child[pos] = gen
            pos = (pos + 1) % n
        return child

    # ---------- mutación (swap) ----------
    def swap_mutation(self, ind: Individual) -> None:
        if random.random() < self.mutation_prob:
            i, j = random.sample(range(self.n_cities), 2)
            ind.chromosome[i], ind.chromosome[j] = ind.chromosome[j], ind.chromosome[i]

    # ---------- una generación ----------
    def next_generation(self, population: List[Individual]) -> List[Individual]:
        ordenada = sorted(population, key=lambda i: i.distance)
        nueva = [i.copy() for i in ordenada[:self.elitism]]  # elitismo
        while len(nueva) < self.population_size:
            p1 = self.roulette_selection(population)
            p2 = self.roulette_selection(population)
            if random.random() < self.crossover_prob:
                h1, h2 = self.order_crossover(p1, p2)
            else:
                h1, h2 = p1.copy(), p2.copy()
            self.swap_mutation(h1)
            self.swap_mutation(h2)
            nueva.extend([h1, h2])
        nueva = nueva[:self.population_size]
        self.evaluate_population(nueva)
        return nueva

    @staticmethod
    def best_of(population: List[Individual]) -> Individual:
        return min(population, key=lambda i: i.distance)
