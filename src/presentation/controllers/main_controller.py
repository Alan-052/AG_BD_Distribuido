"""Orquestador entre la GUI, el dominio y la infraestructura con soporte MPI."""
import threading
import time

from src.domain.services.genetic_algorithm import GeneticAlgorithm
from src.domain.services.statistics_calculator import StatisticsCalculator
from src.infrastructure.distributed.mpi_adapter import MPIAdapter
from src.infrastructure.persistence.matrix_loader import MatrixLoader
from src.infrastructure.persistence.mysql_repository import MySQLRepository
from src.presentation.views.main_window import MainWindow
from src.presentation.views.results_dialog import ResultsDialog


class MainController:
    def __init__(self, view: MainWindow, mpi: MPIAdapter):
        self.view = view
        self.mpi = mpi
        self.matrix = None
        self.view.on_load_matrix = self.load_matrix
        self.view.on_run = self.run

    def load_matrix(self):
        try:
            self.matrix = MatrixLoader.load()
            self.view.set_matrix_status("Matriz 30x30 cargada")
        except Exception as e:
            self.view.show_error(f"No se pudo leer la matriz:\n{e}")

    def run(self):
        if self.matrix is None:
            self.view.show_error("Primero presiona 'Leer matriz de distancias'.")
            return
        try:
            params = self.view.get_params()
            if not (1 <= params["nodos"] <= 4):
                raise ValueError("El número de nodos debe estar entre 1 y 4")
            ga = GeneticAlgorithm(self.matrix, params["poblacion"],
                                  params["p_cruce"], params["p_mutacion"])
        except ValueError as e:
            self.view.show_error(f"Parámetros inválidos:\n{e}")
            return
        self.view.clear_table()
        self.view.set_running(True)
        threading.Thread(target=self._execute, args=(ga, params), daemon=True).start()

    def _execute(self, ga: GeneticAlgorithm, params: dict):
        repo = MySQLRepository()
        db_ok = True
        try:
            repo.connect()
        except Exception:
            db_ok = False

        inicio = time.time()
        poblacion = ga.initial_population()
        historial = []
        mejor_global = ga.best_of(poblacion).copy()

        total_nodes = self.mpi.size

        # Si hay más de un nodo, difundimos los parámetros y la matriz al inicio por Broadcast
        if total_nodes > 1:
            self.mpi.broadcast(params, root=0)
            self.mpi.broadcast(ga.matrix, root=0)

        for g in range(1, params["generaciones"] + 1):
            if g > 1:
                if total_nodes > 1:
                    # 1. Preparar los fragmentos de la población para distribuirlos
                    chunk_size = len(poblacion) // total_nodes
                    chunks = [poblacion[i * chunk_size: (i + 1) * chunk_size] for i in range(total_nodes - 1)]
                    chunks.append(poblacion[(total_nodes - 1) * chunk_size:])  # Residuo

                    # 2. Operación colectiva SCATTER: Reparte equitativamente los chunks a todos los nodos
                    sub_pop = self.mpi.scatter(chunks, root=0)

                    # El maestro evalúa su propia porción local
                    ga.evaluate_population(sub_pop)

                    # 3. Operación colectiva GATHER: Recopila los resultados evaluados de todos los nodos en el maestro
                    evaluated_chunks = self.mpi.gather(sub_pop, root=0)

                    # Reconstruir la población total en el maestro y avanzar generación
                    poblacion = [ind for chunk in evaluated_chunks for ind in chunk]
                    poblacion = ga.next_generation(poblacion)
                else:
                    # Ejecución local si solo hay 1 proceso activo
                    poblacion = ga.next_generation(poblacion)

            stats = StatisticsCalculator.calculate(g, poblacion)
            historial.append(stats.mejor_aptitud)
            mejor_actual = ga.best_of(poblacion)
            if mejor_actual.distance < mejor_global.distance:
                mejor_global = mejor_actual.copy()

            self.view.after(0, self.view.add_row, stats)
            if db_ok:
                try:
                    repo.save_statistics(stats)  # El nodo maestro centraliza las escrituras en MySQL
                except Exception:
                    db_ok = False

        # Al terminar, avisar a los esclavos que cierren el ciclo enviando "EXIT" por Broadcast
        if total_nodes > 1:
            self.mpi.broadcast("EXIT", root=0)

        elapsed = time.time() - inicio
        registro = None
        if db_ok:
            try:
                registro = repo.get_best_historical()
            except Exception:
                pass
            repo.close()
        self.view.after(0, self._finish, historial, mejor_global.as_route(), elapsed, registro)

    def _finish(self, historial, ruta, elapsed, registro):
        self.view.set_running(False)
        ResultsDialog(self.view, historial, ruta, elapsed, registro)