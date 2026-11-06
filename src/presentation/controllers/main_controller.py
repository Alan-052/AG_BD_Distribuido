"""Orquestador entre la GUI, el dominio y la infraestructura."""
import threading
import time

from src.domain.services.genetic_algorithm import GeneticAlgorithm
from src.domain.services.statistics_calculator import StatisticsCalculator
from src.infrastructure.persistence.matrix_loader import MatrixLoader
from src.infrastructure.persistence.mysql_repository import MySQLRepository
from src.presentation.views.main_window import MainWindow
from src.presentation.views.results_dialog import ResultsDialog


class MainController:
    def __init__(self, view: MainWindow):
        self.view = view
        self.matrix = None
        self.view.on_load_matrix = self.load_matrix
        self.view.on_run = self.run

    # ---------- acciones de la GUI ----------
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
            # Valida hiperparámetros creando el AG
            ga = GeneticAlgorithm(self.matrix, params["poblacion"],
                                  params["p_cruce"], params["p_mutacion"])
        except ValueError as e:
            self.view.show_error(f"Parámetros inválidos:\n{e}")
            return
        self.view.clear_table()
        self.view.set_running(True)
        threading.Thread(target=self._execute, args=(ga, params), daemon=True).start()

    # ---------- ejecución (hilo aparte para no congelar la GUI) ----------
    def _execute(self, ga: GeneticAlgorithm, params: dict):
        # TODO (siguiente fase): repartir la población entre nodos con MPIAdapter /
        # RMIAdapter usando params["nodos"] y params["procs_por_nodo"].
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

        for g in range(1, params["generaciones"] + 1):
            if g > 1:
                poblacion = ga.next_generation(poblacion)
            stats = StatisticsCalculator.calculate(g, poblacion)
            historial.append(stats.mejor_aptitud)
            mejor_actual = ga.best_of(poblacion)
            if mejor_actual.distance < mejor_global.distance:
                mejor_global = mejor_actual.copy()
            self.view.after(0, self.view.add_row, stats)
            if db_ok:
                try:
                    repo.save_statistics(stats)
                except Exception:
                    db_ok = False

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
