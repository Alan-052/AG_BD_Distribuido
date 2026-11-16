"""Orquestador entre la GUI, el subproceso MPI y la ventana de resultados."""
import json
import os
import socket
import subprocess
import sys
import threading
from typing import List, Dict

from src.domain.models.statistics import GenerationStatistics
from src.domain.services.genetic_algorithm import GeneticAlgorithm
from src.infrastructure.persistence.matrix_loader import MatrixLoader
from src.presentation.views.main_window import MainWindow
from src.presentation.views.results_dialog import ResultsDialog


class MainController:
    def __init__(self, view: MainWindow):
        self.view = view
        self.matrix = None
        self.process: subprocess.Popen = None
        self.results_dialog: ResultsDialog = None
        self._cancel_requested = False

        self.view.on_load_matrix = self.load_matrix
        self.view.on_run = self.run
        self.view.on_reset = self.reset

    def load_matrix(self):
        try:
            self.matrix = MatrixLoader.load()
            self.view.set_matrix_status("Matriz 30x30 cargada", "green")
        except Exception as e:
            self.view.show_error(f"No se pudo leer la matriz:\n{e}")

    @staticmethod
    def _is_node_reachable(ip: str, port: int = 22, timeout: float = 0.6) -> bool:
        """Verifica conectividad TCP al puerto SSH sin congelar la app."""
        try:
            with socket.create_connection((ip, port), timeout=timeout):
                return True
        except OSError:
            return False

    def _filter_reachable_nodes(self, nodes: List[Dict]) -> List[Dict]:
        valid_nodes = []
        for node in nodes:
            if node["is_master"]:
                valid_nodes.append(node)
                continue
            if self._is_node_reachable(node["ip"]):
                valid_nodes.append(node)
            else:
                print(
                    f"[WARN] Nodo {node['name']} ({node['ip']}) no responde en la red; "
                    f"se omitirá en esta ejecución.",
                    flush=True
                )
        return valid_nodes

    @staticmethod
    def _write_temp_hostfile(nodes: List[Dict]) -> str:
        root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
        hostfile_path = os.path.join(root_dir, "hosts_temp")
        with open(hostfile_path, "w", encoding="utf-8") as f:
            for node in nodes:
                host_entry = "127.0.0.1" if node["is_master"] else node["ip"]
                f.write(f"{host_entry} slots={node['cores']}\n")
        return hostfile_path

    def run(self):
        if self.matrix is None:
            self.view.show_error("Primero presiona 'Leer matriz de distancias'.")
            return

        try:
            params = self.view.get_params()
            # Validación de hiperparámetros con el dominio
            GeneticAlgorithm(self.matrix, params["poblacion"], params["p_cruce"], params["p_mutacion"])
        except ValueError as e:
            self.view.show_error(f"Parámetros inválidos:\n{e}")
            return

        active_nodes = self._filter_reachable_nodes(params["nodes"])
        total_procs = sum(n["cores"] for n in active_nodes)

        if params["poblacion"] < total_procs:
            self.view.show_error(
                f"La población ({params['poblacion']}) debe ser mayor o igual "
                f"al total de núcleos activos ({total_procs})."
            )
            return

        self._close_results_dialog()
        self.view.clear_table()
        self.view.set_running(True)
        self._cancel_requested = False

        threading.Thread(
            target=self._run_mpi_subprocess,
            args=(params, active_nodes, total_procs),
            daemon=True
        ).start()

    def _run_mpi_subprocess(self, params: dict, active_nodes: List[Dict], total_procs: int):
        root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
        hostfile_path = self._write_temp_hostfile(active_nodes)

        payload = json.dumps({
            "poblacion": params["poblacion"],
            "p_cruce": params["p_cruce"],
            "p_mutacion": params["p_mutacion"],
            "generaciones": params["generaciones"],
        })

        cmd = [
            "mpiexec",
            "-n", str(total_procs),
            "--hostfile", hostfile_path,
            sys.executable, "-m", "src.mpi_runner",
            payload
        ]

        try:
            self.process = subprocess.Popen(
                cmd,
                cwd=root_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1
            )

            for raw_line in self.process.stdout:
                if self._cancel_requested:
                    break
                line = raw_line.strip()
                if not line:
                    continue

                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    print(f"[MPI STDOUT] {line}", flush=True)
                    continue

                if event.get("type") == "step":
                    stats = GenerationStatistics(
                        generacion=event["generacion"],
                        mejor_aptitud=event["mejor"],
                        peor_aptitud=event["peor"],
                        promedio=event["promedio"],
                        desv_estandar=event["desv"],
                    )
                    self.view.after(0, self.view.add_row, stats)

                elif event.get("type") == "done":
                    self.view.after(
                        0,
                        self._finish,
                        event["historial"],
                        event["ruta"],
                        event["elapsed"],
                        event["registro"],
                    )

            stderr_output = self.process.stderr.read().strip() if self.process.stderr else ""
            retcode = self.process.wait()
            if retcode != 0 and not self._cancel_requested:
                print(f"[ERROR MPI] Código {retcode}:\n{stderr_output}", flush=True)
                self.view.after(0, self.view.set_running, False)

        except Exception as e:
            if not self._cancel_requested:
                print(f"[ERROR EJECUCIÓN] {e}", flush=True)
                self.view.after(0, self.view.set_running, False)
        finally:
            self.process = None

    def reset(self):
        """Detiene cualquier ejecución activa, cierra la gráfica y limpia la interfaz."""
        self._cancel_requested = True
        if self.process is not None and self.process.poll() is None:
            try:
                self.process.terminate()
                self.process.wait(timeout=1.5)
            except Exception:
                self.process.kill()
            finally:
                self.process = None

        self._close_results_dialog()
        self.view.reset_controls()

    def _close_results_dialog(self):
        if self.results_dialog is not None and self.results_dialog.winfo_exists():
            self.results_dialog.destroy()
        self.results_dialog = None

    def _finish(self, historial, ruta, elapsed, registro):
        self.view.set_running(False)
        self._close_results_dialog()
        self.results_dialog = ResultsDialog(self.view, historial, ruta, elapsed, registro)