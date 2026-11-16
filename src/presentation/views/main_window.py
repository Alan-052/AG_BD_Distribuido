"""Ventana principal: hiperparámetros, selección dinámica de nodos y tabla de estadísticas."""
import tkinter as tk
from tkinter import ttk, messagebox
from typing import List, Dict

from src.config.cluster_config import CLUSTER_NODES


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Algoritmo Genético - Problema del Viajero")
        self.resizable(False, False)
        self.on_load_matrix = None
        self.on_run = None
        self.on_reset = None
        self.node_controls = []
        self._build()

    def _build(self):
        pad = {"padx": 6, "pady": 3}
        left = ttk.Frame(self)
        left.grid(row=0, column=0, sticky="n", padx=8, pady=8)

        # --- Problema ---
        prob = ttk.LabelFrame(left, text="Problema")
        prob.pack(fill="x", pady=4)
        ttk.Label(prob, text="No. de ciudades:").grid(row=0, column=0, sticky="w", **pad)
        self.var_ciudades = tk.StringVar(value="30")
        ttk.Entry(prob, textvariable=self.var_ciudades, width=6, state="readonly").grid(row=0, column=1, **pad)
        ttk.Button(
            prob,
            text="Leer matriz de distancias",
            command=lambda: self.on_load_matrix and self.on_load_matrix()
        ).grid(row=1, column=0, columnspan=2, **pad)
        self.lbl_matriz = ttk.Label(prob, text="Matriz no cargada", foreground="gray")
        self.lbl_matriz.grid(row=2, column=0, columnspan=2, **pad)

        # --- Hiperparámetros ---
        hp = ttk.LabelFrame(left, text="Hiperparámetros")
        hp.pack(fill="x", pady=4)
        self.var_pob = tk.StringVar(value="100")
        self.var_pc = tk.StringVar(value="0.8")
        self.var_pm = tk.StringVar(value="0.1")
        self.var_gen = tk.StringVar(value="200")
        filas = [
            ("Tamaño de población:", self.var_pob),
            ("Prob. recombinación:", self.var_pc),
            ("Prob. mutación:", self.var_pm),
            ("Número de generaciones:", self.var_gen),
        ]
        for i, (txt, var) in enumerate(filas):
            ttk.Label(hp, text=txt).grid(row=i, column=0, sticky="w", **pad)
            ttk.Entry(hp, textvariable=var, width=10).grid(row=i, column=1, **pad)

        # --- Cluster (Checkboxes + Núcleos por nodo) ---
        cl = ttk.LabelFrame(left, text="Nodos del Cluster")
        cl.pack(fill="x", pady=4)

        ttk.Label(cl, text="Activo / Nodo", font=("TkDefaultFont", 8, "bold")).grid(row=0, column=0, sticky="w", **pad)
        ttk.Label(cl, text="Núcleos", font=("TkDefaultFont", 8, "bold")).grid(row=0, column=1, sticky="e", **pad)

        self.node_controls.clear()
        for idx, node in enumerate(CLUSTER_NODES, start=1):
            enabled_var = tk.BooleanVar(value=node.is_master)
            cores_var = tk.StringVar(value=str(node.default_cores))

            chk = ttk.Checkbutton(
                cl,
                text=f"{node.name} ({node.ip})",
                variable=enabled_var
            )
            chk.grid(row=idx, column=0, sticky="w", **pad)

            spin = ttk.Spinbox(cl, from_=1, to=32, textvariable=cores_var, width=4)
            spin.grid(row=idx, column=1, sticky="e", **pad)

            if node.is_master:
                # Nodo 1 obligado activo; checkbox bloqueado pero núcleos editables
                chk.config(state="disabled")
                spin.config(state="normal")
            else:
                spin.config(state="disabled")
                chk.config(command=lambda v=enabled_var, s=spin: self._toggle_node(v, s))

            self.node_controls.append({
                "spec": node,
                "enabled_var": enabled_var,
                "cores_var": cores_var,
                "checkbox": chk,
                "spinbox": spin,
            })

        # --- Botones de acción ---
        actions = ttk.Frame(left)
        actions.pack(pady=8, fill="x")
        self.btn_run = ttk.Button(
            actions, text="Ejecutar AG",
            command=lambda: self.on_run and self.on_run()
        )
        self.btn_run.pack(side="left", expand=True, fill="x", padx=(0, 4))

        self.btn_reset = ttk.Button(
            actions, text="Reiniciar",
            command=lambda: self.on_reset and self.on_reset()
        )
        self.btn_reset.pack(side="right", expand=True, fill="x", padx=(4, 0))

        # --- Tabla de estadísticas ---
        right = ttk.LabelFrame(self, text="Estadísticas")
        right.grid(row=0, column=1, padx=8, pady=8)
        cols = ("generacion", "mejor", "peor", "promedio", "desv")
        heads = ("Generación", "Mejor Apt", "Peor Apt", "Promedio", "Desviación Estándar")
        self.tree = ttk.Treeview(right, columns=cols, show="headings", height=22)
        for c, h in zip(cols, heads):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=110, anchor="center")
        sb = ttk.Scrollbar(right, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left")
        sb.pack(side="right", fill="y")

    @staticmethod
    def _toggle_node(enabled_var: tk.BooleanVar, spinbox: ttk.Spinbox):
        spinbox.config(state="normal" if enabled_var.get() else "disabled")

    def get_params(self) -> dict:
        try:
            poblacion = int(self.var_pob.get().strip())
            generaciones = int(self.var_gen.get().strip())
            p_cruce = float(self.var_pc.get().strip())
            p_mutacion = float(self.var_pm.get().strip())
        except ValueError:
            raise ValueError("Todos los hiperparámetros deben ser valores numéricos válidos.")

        if poblacion < 2:
            raise ValueError("El tamaño de población debe ser al menos 2.")
        if generaciones < 1:
            raise ValueError("El número de generaciones debe ser al menos 1.")
        if not (0.0 < p_cruce < 1.0):
            raise ValueError("La probabilidad de recombinación debe estar entre 0 y 1 (ej. 0.8).")
        if not (0.0 < p_mutacion < 1.0):
            raise ValueError("La probabilidad de mutación debe estar entre 0 y 1 (ej. 0.1).")

        selected_nodes: List[Dict] = []
        for ctrl in self.node_controls:
            if ctrl["enabled_var"].get():
                try:
                    cores = int(ctrl["cores_var"].get().strip())
                except ValueError:
                    raise ValueError(f"Los núcleos en {ctrl['spec'].name} deben ser un número entero.")
                if not (1 <= cores <= 32):
                    raise ValueError(f"Los núcleos en {ctrl['spec'].name} deben estar entre 1 y 32.")

                selected_nodes.append({
                    "name": ctrl["spec"].name,
                    "ip": ctrl["spec"].ip,
                    "is_master": ctrl["spec"].is_master,
                    "cores": cores,
                })

        if not selected_nodes:
            raise ValueError("Debe haber al menos un nodo activo en el clúster.")

        return {
            "poblacion": poblacion,
            "p_cruce": p_cruce,
            "p_mutacion": p_mutacion,
            "generaciones": generaciones,
            "nodes": selected_nodes,
        }

    def set_matrix_status(self, text: str, color: str = "green"):
        self.lbl_matriz.config(text=text, foreground=color)

    def clear_table(self):
        self.tree.delete(*self.tree.get_children())

    def add_row(self, stats):
        self.tree.insert("", "end", values=(
            stats.generacion, f"{stats.mejor_aptitud:.2f}", f"{stats.peor_aptitud:.2f}",
            f"{stats.promedio:.2f}", f"{stats.desv_estandar:.2f}"))
        self.tree.yview_moveto(1.0)

    def set_running(self, running: bool):
        self.btn_run.config(state="disabled" if running else "normal")
        for ctrl in self.node_controls:
            if ctrl["spec"].is_master:
                ctrl["spinbox"].config(state="disabled" if running else "normal")
            else:
                ctrl["checkbox"].config(state="disabled" if running else "normal")
                if running:
                    ctrl["spinbox"].config(state="disabled")
                else:
                    ctrl["spinbox"].config(state="normal" if ctrl["enabled_var"].get() else "disabled")

    def reset_controls(self):
        self.clear_table()
        for ctrl in self.node_controls:
            spec = ctrl["spec"]
            ctrl["cores_var"].set(str(spec.default_cores))
            if spec.is_master:
                ctrl["enabled_var"].set(True)
                ctrl["checkbox"].config(state="disabled")
                ctrl["spinbox"].config(state="normal")
            else:
                ctrl["enabled_var"].set(False)
                ctrl["checkbox"].config(state="normal")
                ctrl["spinbox"].config(state="disabled")
        self.set_running(False)

    def show_error(self, msg: str):
        messagebox.showerror("Error", msg)